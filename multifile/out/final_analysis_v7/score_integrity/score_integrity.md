### Score-integrity audit fragment

files audited: 16; total rows: 3644; canonical rows: 3644; duplicates: 0 (conflicting uids: 0); load-bearing conflict files: 0

| file | model | arch | rows | malformed | invalid score | dup rows | conflict uids | coverage corpus | coverage subset | load-bearing |
|---|---|---|---|---|---|---|---|---|---|---|
| scores_v7_devstral_diff.jsonl | v7_devstral | diff | 324 | 0 | 0 | 0 | 0 | exact | mismatch | False |
| scores_v7_devstral_ctx.jsonl | v7_devstral | ctx | 172 | 0 | 0 | 0 | 0 | mismatch | exact | False |
| scores_v7_devstral_agentic.jsonl | v7_devstral | agentic | 86 | 0 | 0 | 0 | 0 | mismatch | mismatch | False |
| scores_v7_gemma4_diff.jsonl | v7_gemma4 | diff | 324 | 0 | 0 | 0 | 0 | exact | mismatch | False |
| scores_v7_gemma4_ctx.jsonl | v7_gemma4 | ctx | 172 | 0 | 0 | 0 | 0 | mismatch | exact | False |
| scores_v7_gemma4e_diff.jsonl | v7_gemma4e | diff | 324 | 0 | 0 | 0 | 0 | exact | mismatch | False |
| scores_v7_gemma4e_ctx.jsonl | v7_gemma4e | ctx | 172 | 0 | 0 | 0 | 0 | mismatch | exact | False |
| scores_v7_inkling_diff.jsonl | v7_inkling | diff | 324 | 0 | 0 | 0 | 0 | exact | mismatch | False |
| scores_v7_inkling_ctx.jsonl | v7_inkling | ctx | 172 | 0 | 0 | 0 | 0 | mismatch | exact | False |
| scores_v7_qwen35_4b_diff.jsonl | v7_qwen35_4b | diff | 324 | 0 | 0 | 0 | 0 | exact | mismatch | False |
| scores_v7_qwen35_4b_ctx.jsonl | v7_qwen35_4b | ctx | 172 | 0 | 0 | 0 | 0 | mismatch | exact | False |
| scores_v7_qwen35_9b_diff.jsonl | v7_qwen35_9b | diff | 324 | 0 | 0 | 0 | 0 | exact | mismatch | False |
| scores_v7_qwen35_9b_ctx.jsonl | v7_qwen35_9b | ctx | 172 | 0 | 0 | 0 | 0 | mismatch | exact | False |
| scores_v7_qwen4_diff.jsonl | v7_qwen4 | diff | 324 | 0 | 0 | 0 | 0 | exact | mismatch | False |
| scores_v7_qwen4_ctx.jsonl | v7_qwen4 | ctx | 172 | 0 | 0 | 0 | 0 | mismatch | exact | False |
| scores_v7_qwen4_agentic.jsonl | v7_qwen4 | agentic | 86 | 0 | 0 | 0 | 0 | mismatch | mismatch | False |

warnings:
- scores_v7_devstral_diff.jsonl: subset coverage mismatch (missing=0 extra=152)
- scores_v7_devstral_ctx.jsonl: corpus coverage mismatch (missing=152 extra=0)
- scores_v7_devstral_agentic.jsonl: corpus coverage mismatch (missing=238 extra=0)
- scores_v7_devstral_agentic.jsonl: subset coverage mismatch (missing=86 extra=0)
- scores_v7_gemma4_diff.jsonl: subset coverage mismatch (missing=0 extra=152)
- scores_v7_gemma4_ctx.jsonl: corpus coverage mismatch (missing=152 extra=0)
- scores_v7_gemma4e_diff.jsonl: subset coverage mismatch (missing=0 extra=152)
- scores_v7_gemma4e_ctx.jsonl: corpus coverage mismatch (missing=152 extra=0)
- scores_v7_inkling_diff.jsonl: subset coverage mismatch (missing=0 extra=152)
- scores_v7_inkling_ctx.jsonl: corpus coverage mismatch (missing=152 extra=0)
- scores_v7_qwen35_4b_diff.jsonl: subset coverage mismatch (missing=0 extra=152)
- scores_v7_qwen35_4b_ctx.jsonl: corpus coverage mismatch (missing=152 extra=0)
- scores_v7_qwen35_9b_diff.jsonl: subset coverage mismatch (missing=0 extra=152)
- scores_v7_qwen35_9b_ctx.jsonl: corpus coverage mismatch (missing=152 extra=0)
- scores_v7_qwen4_diff.jsonl: subset coverage mismatch (missing=0 extra=152)
- scores_v7_qwen4_ctx.jsonl: corpus coverage mismatch (missing=152 extra=0)
- scores_v7_qwen4_agentic.jsonl: corpus coverage mismatch (missing=238 extra=0)
- scores_v7_qwen4_agentic.jsonl: subset coverage mismatch (missing=86 extra=0)
