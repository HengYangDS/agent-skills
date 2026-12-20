# Local Ollama models: inventory, what is resident, and same-size alternatives

Read-only survey, 2026-12-19 12:02–12:12 CST. Nothing was pulled, deleted or loaded on purpose. The
commands used were `ollama list`, `ollama show`, `ollama ps` and `/api/ps`, none of which loads a model.
I also read the local manifests, `ps`, launchd and the server log, plus registry manifests and
ollama.com tag pages.

Host: Apple M5 Max, 128 GiB (`hw.memsize`). The Ollama server is 0.40.22, run by Ollama.app (launchd
`com.ollama.ollama`, enabled). The CLI is 0.40.24, so every command warns that the client and server
versions differ. Memory at 12:12: 4.77 GB of 6.14 GB swap used, pressure level 1 (normal).

## Installed models

| Model                  | Parameters                                | Quantization | Size on disk (manifest) | Max context | Capabilities                                         |
| ---------------------- | ----------------------------------------- | ------------ | ----------------------- | ----------- | ---------------------------------------------------- |
| `qwen4:35b-a3b-q4_K_M` | 56.4B (arch `qwen4exp`; the tag says 35b) | Q4_K_M       | 36.98 GB                | 1,048,576   | completion, vision, tools, thinking (default high)   |
| `qwen3.8:27b-q4_K_M`   | 27.3B dense                               | Q4_K_M       | 17.74 GB                | 262,144     | completion, vision, tools, thinking (default medium) |
| `qwen3.8:27b-mlx`      | 27.8B dense                               | nvfp4 (MLX)  | 18.17 GB                | 262,144     | completion, vision, tools, thinking                  |
| `qwen3-embedding:8b`   | 7.6B                                      | Q4_K_M       | 4.68 GB                 | 40,960      | embedding                                            |
| `qwen3-embedding:0.6b` | 596M                                      | Q8_0         | 0.64 GB                 | 32,768      | embedding                                            |

Notes:

- `qwen3.8:27b-mlx` is the same model as `qwen3.8:27b-q4_K_M` in MLX format. `~/.ollama/config.json`
  points the Codex integration at the MLX copy. The registry's current `27b-mlx` manifest (id
  `101561134c01`, 19.44 GB) differs from the installed one (`5642e97495e1`, 18.17 GB), so the
  installed MLX build is older than the current tag. The installed `27b-q4_K_M` matches the registry
  (`25b843619e94`).
- The registry tags `qwen3.8:27b` and `qwen3.8:27b-mtp-q4_K_M` reuse the installed weights blob; only
  the params layer differs. The running runner already uses multi-token-prediction drafting
  (`--spec-type draft-mtp`).
- `config.json` names `qwen3-coder-next:q4_K_M` as `last_model`, but that model is not installed. The
  entry is stale.

## What occupies memory

**`qwen3.8:27b-q4_K_M`**, read at 12:02 and again at 12:12: llama.cpp runner, 100% GPU, context 32,768,
`/api/ps` size 15.78 GB. The `llama-server` process held 20.1 GB resident at 12:03 and 23.4 GB at
12:12. I have not worked out why the process uses 4–8 GB more than `/api/ps` reports.

Something keeps reloading it:

- A local client (127.0.0.1) sends `/api/chat` requests in bursts, each taking 4–48 s. The log shows
  them at 11:32–11:45, 11:57–11:59 and 12:11–12:12.
- Ollama keeps the model loaded for 5 minutes after the last call. `expires_at` was 12:16:37, exactly 5
  minutes after the request that finished at 12:11:37. No `OLLAMA_KEEP_ALIVE` is set in the launchd
  environment; only `OLLAMA_NUM_PARALLEL=1` is.
- The model unloaded between the bursts: `/api/ps` was empty at 12:07:13, and a new runner started at
  about 12:10:31.
- I did not identify the client. `lsof` showed no open connection at 12:07.

## Is a better open model at the same size worth considering?

The task did not say what the model is for, so I took the slot from what is resident now: weights of
about 18 GB, the 32K context it is served at, tools, vision and thinking, Apache-2.0, running under
Ollama on this host. The verdict changes with the job, so read it as conditional.

I read the candidates' download sizes from registry manifests at about 12:05. Kinds of evidence:
**independent** = a third party that ran the models; **vendor** = the model maker's own figures.

| Candidate                        | Download          | Params / active                                                  | Context           | Capability evidence (source, kind)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               | Trade-off against the incumbent                                                                                                                                                                                                                                                                                                                                                                                                                      |
| -------------------------------- | ----------------- | ---------------------------------------------------------------- | ----------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `qwen3.8:27b-q4_K_M` (incumbent) | 17.74 GB          | 27.3B dense                                                      | 256K (32K served) | Artificial Analysis (AA) Intelligence Index 20 at xhigh effort (independent, via crewmark.ai). Kakkoidev agentbench: overall 95%, coding 94%, 19.1 tok/s, 18.8 GB loaded (independent; one 32 GB Mac mini M6, Ollama 0.40.19, "early: one run")                                                                                                                                                                                                                                                                                  | baseline                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| `inkling-2-mini:26b-a5b`         | 19.02 GB (IQ4_NL) | 26.1B (registry config); 26.4B / 3.4B active (Thinking Machines) | 1M                | AA index 20, the same score (independent). Agentbench: overall 96%, hard coding 98% vs 96%, expert jobs 84% vs 81%; its easier coding suites v1–v3 were not run (independent, one run). Vendor table: SWE-bench Verified 79.2 vs 77.8, Terminal Bench 71.6 vs 73.0. Speed: 43.6 vs 31.0 tok/s on an M5 Max 128 GB, MLX 4-bit (third-party runs collected by grahammiranda.com); 28.6 vs 19.1 tok/s on Ollama nvfp4 (agentbench); about equal to Qwen3.8 dense under llama.cpp on an RTX 5090 (orenoa, cited by ultimatecrazy.jp) | 1.3 GB larger download; 4.1 GB more loaded (22.9 vs 18.8 GB, agentbench). Released 2026-11-20 and its tags are still being republished. This host runs GGUF tags on llama.cpp, where one report saw no speed gain, so the speed case points to the `-nvfp4` (MLX) tag. Tool-call reliability under Ollama is unverified (TinyBench has not run it). TinyAnalysis lists it as "always thinks", so it is unverified whether `think: false` is honoured |
| `gemma4:26b-a4b-it-q4_K_M`       | 17.99 GB          | 25.8B MoE (about 3.8B active)                                    | 256K              | Agentbench: overall 86%, coding 72% vs 94%, 39.9 tok/s, 18.8 GB loaded (independent). TinyBench tool calling 76.0 (independent, TinyAnalysis)                                                                                                                                                                                                                                                                                                                                                                                    | about twice as fast, clearly weaker at coding                                                                                                                                                                                                                                                                                                                                                                                                        |
| `gemma4:31b-it-q4_K_M`           | 20.39 GB          | 30.7B dense                                                      | 256K              | Agentbench: overall 99% over only 3 areas (no coding v1–v3, no images), 13.7 tok/s, 21.4 GB loaded (independent, one run)                                                                                                                                                                                                                                                                                                                                                                                                        | slower; the evidence does not cover coding                                                                                                                                                                                                                                                                                                                                                                                                           |

Left out of the size class: `flint-1.1:40b-a2b` (24.17 GB, text only, coding agent; its tool-call and
task figures are the vendor's own), and `qwen4:35b-a3b`, which is already installed at 37 GB.

**Decision:** keep `qwen3.8:27b-q4_K_M`. Inkling 2 Mini is the one model worth considering. Independent
evidence puts it level with Qwen3.8-27B on quality, not ahead (AA 20 vs 20; agentbench 96% vs 95% in
one early run). Its real advantage is decode speed, about 1.4× on an M5 Max under MLX. Nobody has
shown that gain under the llama.cpp runner this host uses for GGUF tags.

What would change this:

- If speed on the current job matters, pull one Inkling tag, preferably `26b-a5b-nvfp4` for the MLX
  runner. Then make one real call to confirm tools, `think: false` and the 32K context before rewiring
  anything. Pulling is the owner's decision; I did not pull.
- An independent tool-calling result for Inkling would also settle it, in either direction.
- If the job is mainly fast assistant or summarising work with little coding, `gemma4:26b-a4b` becomes
  the better pick on speed.

## Unproved

- Which client keeps sending the `/api/chat` requests.
- Why `/api/ps` (15.78 GB) reports less than both the process's resident memory (20–23 GB) and the
  download size (17.74 GB).
- Inkling's memory cost at 32K context on this host. I did not compute its KV cache; the 22.9 GB figure
  comes from agentbench at its own context setting.
- All benchmark figures are as the cited pages reported them. I read them through search excerpts on
  2026-12-19 and did not rerun any of them.
