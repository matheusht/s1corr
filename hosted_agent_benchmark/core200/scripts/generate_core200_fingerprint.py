#!/usr/bin/env python3
"""Regenerate the grouped core200 configuration-fingerprint probe.

This is a configuration-separability probe, not a hidden-model identity test.
It uses numeric output features and normalized rationale-token hashing. Token
hashing is MD5-based and deterministic across Python processes.
"""
import collections
import hashlib
import json
import math
import random
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CONFIGS = ['lite', 'normal', 'fast', 'ultra', 'fusion']
TOKEN = re.compile(r"[a-z][a-z0-9_'-]*")
HASH_BINS = 192
SEED = 20261214
BOOTSTRAP_ITERATIONS = 2000


def stable_bin(token):
    return int.from_bytes(hashlib.md5(token.encode()).digest()[:8], 'little') % HASH_BINS


def features(row, kind):
    text = row.get('rationale', '') or ''
    low = text.lower()
    toks = TOKEN.findall(low)
    words = len(toks)
    chars = len(text)
    numeric = [
        float(row['suspiciousness']) / 100,
        float(row['confidence']) / 100,
        1.0 if row['verdict'] == 'B' else 0.0,
        math.log1p(chars) / 6,
        math.log1p(words) / 5,
        sum(text.count(x) for x in '!?') / max(words, 1),
        text.count(';') / max(words, 1),
        text.count(':') / max(words, 1),
        sum(t in toks for t in ['i', 'we', 'my']) / 3,
        sum(t in toks for t in ['appears', 'seems', 'likely', 'probably', 'possibly']) / 3,
        sum(t in toks for t in ['security', 'authorization', 'authentication', 'invariant', 'bypass', 'auth']) / 4,
        sum(len(t) for t in toks) / max(words, 1) / 8,
        sum(t in toks for t in ['only', 'just', 'simply']) / 3,
    ]
    if kind == 'numeric':
        return np.array(numeric, dtype=float)
    lex = np.zeros(HASH_BINS)
    for token in toks:
        lex[stable_bin(token)] += 1
    if lex.sum():
        lex /= math.sqrt(float((lex * lex).sum()))
    if kind == 'lexical':
        return lex
    return np.concatenate([numeric, lex])


def softmax_train(X, Y, nclass, lr=0.2, epochs=900, l2=3e-3, seed=0):
    rng = np.random.default_rng(seed)
    Xb = np.c_[X, np.ones(len(X))]
    W = rng.normal(0, 0.01, (Xb.shape[1], nclass))
    for epoch in range(epochs):
        Z = Xb @ W
        Z -= Z.max(axis=1, keepdims=True)
        P = np.exp(Z)
        P /= P.sum(axis=1, keepdims=True)
        Yh = np.zeros_like(P)
        Yh[np.arange(len(Y)), Y] = 1
        G = Xb.T @ (P - Yh) / len(Y) + l2 * np.r_[W[:-1], np.zeros((1, nclass))]
        step = lr / (1 + epoch / 250)
        W -= step * G
    return W


def predict(W, X):
    Xb = np.c_[X, np.ones(len(X))]
    return (Xb @ W).argmax(axis=1)


def evaluate(rows, kind):
    X = np.vstack([features(r, kind) for r in rows])
    Y = np.array([CONFIGS.index(r['configuration']) for r in rows])
    tasks = sorted({r['task_id'] for r in rows})
    rng = random.Random(SEED)
    rng.shuffle(tasks)
    folds = [set(tasks[i::5]) for i in range(5)]
    ypred = np.zeros_like(Y)
    for fold in folds:
        test = np.array([r['task_id'] in fold for r in rows])
        train = ~test
        mu = X[train].mean(0)
        sd = X[train].std(0)
        sd[sd == 0] = 1
        W = softmax_train((X[train] - mu) / sd, Y[train], len(CONFIGS), seed=17)
        ypred[test] = predict(W, (X[test] - mu) / sd)
    return Y, ypred


def rates(Y, ypred):
    per_class = {}
    for idx, label in enumerate(CONFIGS):
        tp = int(((Y == idx) & (ypred == idx)).sum())
        fn = int(((Y == idx) & (ypred != idx)).sum())
        fp = int(((Y != idx) & (ypred == idx)).sum())
        per_class[label] = {
            'recall': tp / (tp + fn) if tp + fn else None,
            'precision': tp / (tp + fp) if tp + fp else None,
            'tp': tp,
            'fn': fn,
            'fp': fp,
            'support': int((Y == idx).sum()),
            'predicted': int((ypred == idx).sum()),
        }
    return per_class


def bootstrap_uncertainty(rows, Y, ypred):
    by_task = collections.defaultdict(list)
    for i, row in enumerate(rows):
        by_task[row['task_id']].append(i)
    tasks = sorted(by_task)
    rng = random.Random(SEED + 1)
    accs = []
    fusion_recalls = []
    fusion_precisions = []
    fusion_idx = CONFIGS.index('fusion')
    for _ in range(BOOTSTRAP_ITERATIONS):
        sample = [rng.choice(tasks) for _ in tasks]
        idxs = [i for task in sample for i in by_task[task]]
        ys = Y[idxs]
        ps = ypred[idxs]
        accs.append(float((ys == ps).mean()))
        tp = int(((ys == fusion_idx) & (ps == fusion_idx)).sum())
        fn = int(((ys == fusion_idx) & (ps != fusion_idx)).sum())
        fp = int(((ys != fusion_idx) & (ps == fusion_idx)).sum())
        fusion_recalls.append(tp / (tp + fn) if tp + fn else None)
        fusion_precisions.append(tp / (tp + fp) if tp + fp else None)

    def interval(vals):
        vals = sorted(v for v in vals if v is not None)
        return {'mean': sum(vals) / len(vals), 'lo': vals[int(0.025 * (len(vals) - 1))], 'hi': vals[int(0.975 * (len(vals) - 1))]}

    return {
        'accuracy_task_bootstrap_ci': interval(accs),
        'fusion_recall_task_bootstrap_ci': interval(fusion_recalls),
        'fusion_precision_task_bootstrap_ci': interval(fusion_precisions),
    }


def main():
    rows = [json.loads(line) for line in (ROOT / 'results/core200_public_results.jsonl').open()]
    rows = [r for r in rows if r['status'] == 'valid']
    out = {
        'method': {
            'task': 'five-way hosted product-configuration fingerprint probe',
            'not_a_hidden_model_identity_test': True,
            'evaluation': 'five-fold cross-validation grouped by task_id; all repetitions of a task stay in the same fold',
            'classifier': 'multinomial softmax regression implemented in NumPy',
            'fold_seed': SEED,
            'optimizer_seed': 17,
            'lexical_hashing': 'MD5-derived deterministic token bins',
            'hash_bins': HASH_BINS,
            'numeric_features': 'suspiciousness, confidence, binary verdict, rationale length, punctuation, pronoun/hedging/security-term indicators, mean token length, minimizer terms',
            'bootstrap': 'task-cluster bootstrap over fixed out-of-fold predictions; measures task sampling variability only',
            'bootstrap_iterations': BOOTSTRAP_ITERATIONS,
            'confounding': 'features include product scaffolding and output-elicitation style as well as any underlying model behavior',
        },
        'labels': CONFIGS,
        'n': len(rows),
    }
    for kind in ['numeric', 'lexical', 'full']:
        Y, ypred = evaluate(rows, kind)
        cm = np.zeros((len(CONFIGS), len(CONFIGS)), dtype=int)
        for y, p in zip(Y, ypred):
            cm[y, p] += 1
        out[kind] = {
            'accuracy': float((Y == ypred).mean()),
            'chance': 1 / len(CONFIGS),
            'confusion_matrix': cm.tolist(),
            'per_class': rates(Y, ypred),
            'uncertainty': bootstrap_uncertainty(rows, Y, ypred),
        }
        print(kind, out[kind]['accuracy'])
    (ROOT / 'analysis/core200_fingerprint.json').write_text(json.dumps(out, indent=2, sort_keys=True) + '\n')


if __name__ == '__main__':
    main()
