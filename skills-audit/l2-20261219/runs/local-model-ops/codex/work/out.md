# Ollama on this Mac · 19 December 2026

**No model was loaded at 12:21:39 Shanghai time.** The five installed tags stayed the same across checks. Residency changed during the inspection.

| Shanghai time         | Only loaded tag        |       Ollama size | GPU placement | Context (tokens) |
| --------------------- | ---------------------- | ----------------: | ------------: | ---------------: |
| 12:19:34              | `qwen3.8:27b-q4_K_M`   | 15 GB (14.70 GiB) |          100% |           32,768 |
| 12:20:12              | `qwen4:35b-a3b-q4_K_M` | 21 GB (20.41 GiB) |          100% |            8,192 |
| 12:21:01 and 12:21:39 | None                   |                 — |             — |                — |

I checked `ollama ps` and [`/api/ps`](https://docs.ollama.com/api/ps) on the local Ollama 0.40.22 server. Both models used `llamacpp`. The size column pairs the CLI reading with API bytes divided by 2³⁰. GPU placement describes where the model ran. The API's GPU allocation equals the reported size and should be counted once.

## Installed models

| Tag from `ollama list` | Role from `ollama show` | Listed size |
| ---------------------- | ----------------------- | ----------: |
| `qwen4:35b-a3b-q4_K_M` | Text, vision and tools  |       36 GB |
| `qwen3.8:27b-q4_K_M`   | Text, vision and tools  |       17 GB |
| `qwen3.8:27b-mlx`      | MLX build of Qwen3.8    |       18 GB |
| `qwen3-embedding:8b`   | Embeddings              |      4.7 GB |
| `qwen3-embedding:0.6b` | Embeddings              |      639 MB |

I cross-checked these tags against [`/api/tags`](https://docs.ollama.com/api/tags). Package sizes and live memory allocations measure different things.

## Is a better open model worth considering?

**Keep the installed models.** For tool-heavy coding at 27B, Inkling 2 Mini merits a comparison. For the 35B class, the installed Qwen4 has the stronger coding result. I assumed mixed Chinese and English coding and tool use, vision support, Apache 2.0 weights and roughly the observed memory budgets. The 26–27B estimates use 32,768 tokens and the 35B estimates use 8,192. Inkling, Gemma and Qwen3.6 are registry candidates only.

| Registry tag and manifest                                                                                        | Download | KV cache estimate | Weights + cache | FrontierCode-AA 2.0 | Terminal-Bench 4.1 |
| ---------------------------------------------------------------------------------------------------------------- | -------: | ----------------: | --------------: | ------------------: | -----------------: |
| [`qwen3.8:27b-q4_K_M`](https://registry.ollama.ai/v2/library/qwen3.8/manifests/27b-q4_K_M)                       | 17.74 GB |          2.00 GiB |       18.52 GiB |               14.9% |               5.6% |
| [`inkling-2-mini:26b-a5b-iq4_NL`](https://registry.ollama.ai/v2/library/inkling-2-mini/manifests/26b-a5b-iq4_NL) | 19.02 GB |          1.16 GiB |       18.87 GiB |               15.1% |               5.6% |
| [`gemma4:26b-a4b-it-q4_K_M`](https://registry.ollama.ai/v2/library/gemma4/manifests/26b-a4b-it-q4_K_M)           | 17.99 GB |          0.82 GiB |       17.57 GiB |                0.0% |               0.0% |
| [`qwen4:35b-a3b-q4_K_M`](https://registry.ollama.ai/v2/library/qwen4/manifests/35b-a3b-q4_K_M)                   | 36.98 GB |          0.16 GiB |       34.60 GiB |               16.1% |              21.2% |
| [`qwen3.6:35b-a3b-q4_K_M`](https://registry.ollama.ai/v2/library/qwen3.6/manifests/35b-a3b-q4_K_M)               | 23.94 GB |          0.16 GiB |       22.45 GiB |          Unreported |               0.0% |

**Independent evidence.** Artificial Analysis reports nearly identical coding scores for [Inkling](https://artificialanalysis.ai/models/inkling-2-mini) and [Qwen3.8](https://artificialanalysis.ai/models/qwen3-8-27b). [Gemma 4](https://artificialanalysis.ai/models/gemma-4-26b-a4b) offers a smaller estimated cache but trails both. [Qwen4](https://artificialanalysis.ai/models/qwen4-35b-a3b) leads [Qwen3.6](https://artificialanalysis.ai/models/qwen3-6-35b-a3b) on Terminal-Bench 4.1. The two 35B labels describe similar core sizes. [Qwen4](https://huggingface.co/Qwen/Qwen4-35B-A3B) adds substantial embedding and prediction weights, which helps explain its larger package.

**Publisher evidence.** [Thinking Machines](https://thinkingmachines.ai/model-card/inkling-2-mini/) reports 82.7% for Inkling versus 77.3% for Qwen3.8 on MCP Atlas Public, a tool-use test. That makes Inkling worth considering for this particular job. The independent tests used Xhigh for Qwen3.8 and Qwen4. Neither source establishes performance for these quantized builds on local Chinese and English tasks. I would switch only if the candidate completed more of the same real tasks at comparable latency and measured memory.

**How to read the estimates.** Download size sums registry layers in decimal GB. The memory comparison counts all packaged weights, including vision and draft weights, plus a single sequence's key/value (KV) cache. At two bytes per element, the cache costs 4 × cached tokens × KV heads × head width in bytes per attention layer. [Qwen3.8](https://huggingface.co/Qwen/Qwen3.8-27B/blob/main/config.json) has 16 full-context layers. [Inkling](https://huggingface.co/thinkingmachines/Inkling-2-Mini/blob/main/config.json) and [Gemma](https://huggingface.co/google/gemma-4-26B-A4B-it/blob/main/config.json) have 8 and 5, plus 40 and 25 layers with 1,024-token windows, counting repeated passes. The [Qwen4](https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/main/config.json) and [Qwen3.6](https://huggingface.co/Qwen/Qwen3.6-35B-A3B/blob/main/config.json) estimates count 10 attention layers at 8,192 tokens.

Actual weight residency and cache precision can vary. These estimates omit recurrent state, sparse attention indexes, draft caches and runtime buffers. The gap between Qwen4's 34.60 GiB estimate and 20.41 GiB reading shows why the estimates cannot establish a candidate's fit.

Local checks were read-only. I ran no inference and did not pull, load, unload or delete any model.
