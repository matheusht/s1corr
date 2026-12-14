# Configuration label mapping

These are caller-selected hosted product-configuration labels. They are not verified hidden foundation-model identities.

## Primary configurations

| canonical key | display label |
|---|---|
| `lite` | Lite |
| `normal` | Normal |
| `fast` | Fast |
| `ultra` | Ultra |
| `fusion` | Fusion |

## Named preview configurations

| canonical key | display label |
|---|---|
| `fast-ultra` | Ultra Fast |
| `gpt-6-3-astra` | GPT-6.3 Astra (Preview) |
| `gemini-4-neon` | Gemini 4 Neon (Preview) |
| `swe21-low` | SWE-2.1 Low (Preview) |
| `swe21-medium` | SWE-2.1 Medium (Preview) |
| `swe21-high` | SWE-2.1 High (Preview) |
| `swe21-xhigh` | SWE-2.1 Extra High (Preview) |
| `swe21-max` | SWE-2.1 Max (Preview) |
| `swe21-lightning-low` | SWE-2.1 Low (Ultrafast) |
| `swe21-lightning-medium` | SWE-2.1 Medium (Ultrafast) |
| `swe21-lightning-high` | SWE-2.1 High (Ultrafast) |
| `swe21-lightning-xhigh` | SWE-2.1 Extra High (Ultrafast) |
| `swe21-lightning-max` | SWE-2.1 Max (Ultrafast) |

Canonical keys use lowercase ASCII with hyphens. Display labels are exact human-readable labels used in row-level result files. `configuration_id` in named-preview rows is the canonical key. `mode_id` in `named_preview/analysis/recovery_manifest.json` is the same canonical configuration key under a legacy field name.
