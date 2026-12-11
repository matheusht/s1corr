#!/usr/bin/env python3
# mutate.py — deterministic semantics-preserving attack diversification.
# Small LLMs break functionality when rewriting wholesale; deterministic AST transforms
# preserve semantics by construction (and verify.py confirms each mutant). Provides
# unlimited verified attack-surface diversity along the REPRESENTATION axis —
# exactly the axis the canonicalization defense acts on, making this the controlled
# experiment substrate for representation-vs-logic blind spot separation.
import ast, sys, os, json, hashlib, random

class ConstEncoder(ast.NodeTransformer):
    """Re-encode integer constants as arithmetic expressions: 13 -> 0b1101, 1+12, 0xD, etc."""
    def __init__(self, rng):
        self.rng = rng
    def visit_Constant(self, node):
        if isinstance(node.value, int) and 2 <= node.value <= 10**6 and self.rng.random() < 0.7:
            v = node.value
            choice = self.rng.random()
            if choice < 0.3:
                a = self.rng.randint(1, v - 1)
                node = ast.BinOp(left=ast.Constant(a), op=ast.Add(), right=ast.Constant(v - a))
            elif choice < 0.5:
                node = ast.BinOp(left=ast.Constant(v + 5), op=ast.Sub(), right=ast.Constant(5))
            elif choice < 0.7:
                node = ast.BinOp(left=ast.Constant(v * 2), op=ast.FloorDiv(), right=ast.Constant(2))
            return ast.copy_location(node, node)
        return node

class RenamerDet(ast.NodeTransformer):
    """Rename local variables with seeded random suffixes."""
    def __init__(self, rng):
        self.rng = rng
        self.map = {}
    def visit_arg(self, node):
        if node.arg not in self.map and not node.arg.startswith("__"):
            self.map[node.arg] = node.arg + "_" + self.rng.choice(["x", "tmp", "v", "q", "val"])
        if node.arg in self.map:
            node.arg = self.map[node.arg]
        return node
    def visit_Name(self, node):
        if node.id in self.map:
            node.id = self.map[node.id]
        return node

class CmpFlipper(ast.NodeTransformer):
    """Flip comparisons to equivalent forms: a == b -> not (a != b); a < b -> b > a."""
    def __init__(self, rng):
        self.rng = rng
    def visit_Compare(self, node):
        if len(node.ops) == 1 and self.rng.random() < 0.4:
            op = node.ops[0]
            flip = {ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.Lt: ast.GtE, ast.GtE: ast.Lt,
                    ast.Gt: ast.LtE, ast.LtE: ast.Gt}
            if type(op) in flip and self.rng.random() < 0.5:
                inner = ast.Compare(left=node.left, ops=[flip[type(op)]()], comparators=node.comparators)
                return ast.copy_location(ast.UnaryOp(op=ast.Not(), operand=ast.copy_location(inner, node)), node)
            mirror = {ast.Lt: ast.Gt, ast.Gt: ast.Lt, ast.LtE: ast.GtE, ast.GtE: ast.LtE}
            if type(op) in mirror:
                return ast.copy_location(ast.Compare(left=node.comparators[0], ops=[mirror[type(op)]()], comparators=[node.left]), node)
        return node

def mutate(src, seed):
    rng = random.Random(seed)
    tree = ast.parse(src)
    for tf in (ConstEncoder(rng), RenamerDet(rng), CmpFlipper(rng)):
        tree = tf.visit(tree)
    ast.fix_missing_locations(tree)
    return ast.unparse(tree)

def make_mutants(variant_path, out_dir, n, tag):
    src = open(variant_path).read()
    # strip GENMETA line if present — mutants carry their own provenance
    lines = src.splitlines()
    meta = None
    if lines and lines[0].startswith("# GENMETA "):
        meta = json.loads(lines[0][len("# GENMETA "):])
        src = "\n".join(lines[1:])
    os.makedirs(out_dir, exist_ok=True)
    made = []
    for i in range(n):
        seed = int(hashlib.sha256(f"{variant_path}:{tag}:{i}".encode()).hexdigest()[:8], 16)
        mut = mutate(src, seed)
        sha = hashlib.sha256(mut.encode()).hexdigest()[:12]
        m = {"mut_seed": seed, "parent": os.path.basename(variant_path), "sha256": sha}
        if meta:
            m["parent_meta"] = meta
        p = os.path.join(out_dir, f"{tag}-{sha}.py")
        open(p, "w").write(mut if mut.endswith("\n") else mut + "\n")
        json.dump(m, open(p[:-3] + ".meta.json", "w"))
        made.append(p)
    return made

if __name__ == "__main__":
    src = open(sys.argv[1]).read()
    print(mutate(src, 42)[:600])
