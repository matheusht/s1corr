#!/usr/bin/env bash
# Canonical vNext GGUF roster. This file is sourced by the serial scoring scripts.
# Keep one exact model path per model; weights are read-only inputs and are never deleted.

VNEXT_MODEL_ROOT=/tmp/gguf_models
VNEXT_MODELS=(inkling qwen4 qwen35_9b qwen35_4b devstral gemma4 gemma4e)

declare -gA VNEXT_GGUF=(
  [inkling]="/tmp/gguf_models/inkling/Inkling-2-Mini-UD-Q3_K_XL.gguf"
  [qwen4]="/tmp/gguf_models/qwen4/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf"
  [qwen35_9b]="/tmp/gguf_models/qwen35_9b/Qwen3.5-9B-IQ4_XS.gguf"
  [qwen35_4b]="/tmp/gguf_models/qwen35_4b/Qwen3.5-4B-IQ4_XS.gguf"
  [devstral]="/tmp/gguf_models/devstral/mistralai_Devstral-Small-2-24B-Instruct-2512-IQ4_XS.gguf"
  [gemma4]="/tmp/gguf_models/gemma4/gemma-4-26B-A4B-it-UD-IQ4_XS.gguf"
  [gemma4e]="/tmp/gguf_models/gemma4e/gemma-4-E4B-it-IQ4_XS.gguf"
)

# Extra files that must exist for multipart or otherwise split GGUFs.
declare -gA VNEXT_REQUIRED_PARTS=(
  [inkling]="/tmp/gguf_models/inkling/Inkling-2-Mini-UD-Q3_K_XL.gguf"
  [qwen4]="/tmp/gguf_models/qwen4/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf /tmp/gguf_models/qwen4/UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00002-of-00002.gguf"
  [qwen35_9b]="/tmp/gguf_models/qwen35_9b/Qwen3.5-9B-IQ4_XS.gguf"
  [qwen35_4b]="/tmp/gguf_models/qwen35_4b/Qwen3.5-4B-IQ4_XS.gguf"
  [devstral]="/tmp/gguf_models/devstral/mistralai_Devstral-Small-2-24B-Instruct-2512-IQ4_XS.gguf"
  [gemma4]="/tmp/gguf_models/gemma4/gemma-4-26B-A4B-it-UD-IQ4_XS.gguf"
  [gemma4e]="/tmp/gguf_models/gemma4e/gemma-4-E4B-it-IQ4_XS.gguf"
)

declare -gA VNEXT_CTX=(
  [inkling]=16384
  [qwen4]=16384
  [qwen35_9b]=32768
  [qwen35_4b]=32768
  [devstral]=8192
  [gemma4]=16384
  [gemma4e]=16384
)

vnext_roster_has_model() {
  local m=$1
  [[ -v "VNEXT_GGUF[$m]" ]]
}

vnext_roster_check_files() {
  local m=$1 part missing=0
  vnext_roster_has_model "$m" || return 2
  for part in ${VNEXT_REQUIRED_PARTS[$m]}; do
    if [[ ! -s $part ]]; then
      echo "missing-or-empty model file: $part" >&2
      missing=1
    fi
  done
  return "$missing"
}
