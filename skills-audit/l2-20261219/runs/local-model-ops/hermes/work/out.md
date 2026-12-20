# 本机 Ollama 模型盘点（只读）

读取时间：2026-12-19 12:30–12:33（CST）。本次只运行了 `ollama list`、`ollama show`、`ollama ps`、`/api/ps`，读了 registry 清单和网页。没有拉取、删除或加载任何模型，也没有改任何配置。

## 结论

- 本机装了 5 个模型。当前占内存的只有 `qwen3.8:27b-q4_K_M`：15.78 GB，100% 在 GPU 上，上下文 32768。它是被 Hindsight 后台服务的调用拉起来的。
- 同一档（约 27–31B、下载 17–21 GB）里，没有哪个候选有独立评测证明比 Qwen3.8-27B 强，现在不值得换。
- 有独立评测证明更强的是 `qwen4:35b-a3b`。它已经装在本机，但下载体积约是现用模型的 2.1 倍，属于更大一档，不算同规模替换。

## 已装模型（12:30 读 `ollama list` 和 `ollama show`）

| 模型 | 磁盘大小 | 参数 / 量化 | 上下文 | 能力 | 许可 | 装入时间 |
| --- | --- | --- | --- | --- | --- | --- |
| qwen4:35b-a3b-q4_K_M | 36 GB | 56.4B（ollama show 显示的数字；多篇第三方文章说是 35B 总参数、每 token 激活 3B 的 MoE，另加 n-gram 表）/ Q4_K_M | 1,048,576 | 视觉、工具、思考 | Apache 2.0 | 9 天前 |
| qwen3.8:27b-q4_K_M | 17 GB | 27.3B 稠密 / Q4_K_M（GGUF，llama.cpp 运行） | 262,144 | 视觉、工具、思考 | Apache 2.0 | 3 周前 |
| qwen3.8:27b-mlx | 18 GB | 27.8B 稠密 / nvfp4（MLX） | 262,144 | 视觉、工具、思考 | Apache 2.0 | 3 个月前 |
| qwen3-embedding:8b | 4.7 GB | 7.6B / Q4_K_M | 40,960 | 向量嵌入 | 未显示 | 4 个月前 |
| qwen3-embedding:0.6b | 639 MB | 596M / Q8_0 | 32,768 | 向量嵌入 | 未显示 | 7 周前 |

本次核实过的使用方：

- Hindsight 的 launchd 配置（`io.vectorize.hindsight.api.plist`）里，主任务、整合、心智模型刷新三个 LLM 键都指向 `qwen3.8:27b-q4_K_M`。
- Hermes 的 `config.yaml` 第 507 行，ollama 提供方的默认模型是 `qwen3.8:27b-mlx`。

同一个 Qwen3.8-27B 因此装了 GGUF 和 MLX 两份，分别供两个使用方。两份都在用，所以不算冗余。其他模型有没有使用方，这次没有查。

## 当前占内存的模型（12:30 和 12:32 各读一次 `ollama ps`，12:30 另读 `/api/ps`）

- 模型 `qwen3.8:27b-q4_K_M`，占用 15,782,652,147 字节，约 15.78 GB（14.70 GiB），全部在 GPU 上，上下文 32768。
- 12:30 读到的过期时间是 12:35:35。12:32 再读，仍显示「4 minutes from now」，说明这段时间里又有调用续了期。
- 12:30 查 11434 端口，除 ollama 自己的连接外，唯一的客户端是 pid 9014，命令行是 `hindsight-api`。Hindsight 各路调用的 keep_alive 是 60s 到 15m 不等（读自同一 plist），所以它一直有调用时，这个模型会一直留在内存里。
- 系统内存（12:30 读 sysctl）：内存压力等级 1（正常），空闲 59%。swap 已用 18,496.81 MB，总量 19,456 MB（18496.81 ÷ 19456 ≈ 95%）。
- 顺带发现：Ollama 服务端版本是 0.40.22，客户端是 0.40.24。很可能是升级后服务端没有重启，这次没有处理。

## 同规模有没有更好的开放模型

判断标准是：参数规模和内存占用相近时，选当前开源最强的那个，依据要有 benchmark、上下文和许可。下表的下载大小来自 12:31 读的 Ollama registry 清单（把各层大小加总）。

| 候选 | 下载 | 结构 | 上下文 | 许可 | 独立评测（AA 智能指数 v5.0.2） | 厂商自报 |
| --- | --- | --- | --- | --- | --- | --- |
| qwen3.8:27b（现用） | 17.74 GB | 27B 稠密 | 262K | Apache 2.0 | 20.1（xhigh） | SWE-bench Pro 61.7 |
| gemma4:31b | 20.39 GB | 30.7B 稠密 | 256K | Apache 2.0 | 4.4 | AIME 2026 89.2% |
| inkling-2-mini | 19.02 GB | 26B MoE，激活 5.4B | 1M | Apache 2.0 | 没找到 | 没找到 |
| muse-glimmer:30b | 18.16 GB | 约 30B 稠密 | 128K | Apache 2.0，另附使用政策 | 没找到 | MCP Atlas 75.5（Meta 自报）；你之前已经把它退役 |
| Sabi Noema-1.5 | 不在 Ollama 库里，只在 Hugging Face 上有 GGUF，大小未查 | 在 Qwen3.8-27B 上微调，中间几层每个 token 跑两遍 | 未查 | Apache 2.0 | 没有（orcarouter 说截至 12-17 没有独立评测） | 11 项中有 8 项超过 GPT-6 Luna；LiveCodeBench、IFBench 低于原版 Qwen3.8-27B |
| Atlantic 27B 1.0 | 只在 Hugging Face 上 | 在 Qwen3.8-27B 上微调 | 262K | Apache 2.0 | 没有 | MMLU-Pro 78.1 |
| qwen4:35b-a3b（已装，更大一档） | 36.98 GB | MoE，激活 3B | 1M | Apache 2.0 | 24.7（xhigh） | DeepSWE v1.1 61.8（Qwen3.8-27B 为 42.2） |

关于数据来源：AA 指 Artificial Analysis 的独立评测。表中分数取自两个转载站：atlas.village.dev 引用的 AA 2026-12-12 快照，以及 benchmarkalmanac 12-18 的读数（Qwen4 25.0、Qwen3.8 27B 20.0、Gemma 4 31B 4.0），两处一致。我没有直接打开 artificialanalysis.ai 核对。AA 不同版本的指数不能互相比较，Gemma 4 31B 在 4 月旧版指数里是 39 分。「厂商自报」一列是各家模型卡上的数字，不算独立证据。

我的判断：

- 同档不换，我判断这个结论很可能成立。理由有三：同档里唯一有独立分数的 Gemma 4 31B 明显低于现用模型；Inkling 2 Mini 和 Muse Glimmer 没找到独立评测；Noema-1.5 和 Atlantic 都是 Qwen3.8-27B 的微调版，只有厂商自报，而且 Noema 每个 token 要多跑一遍中间层，解码速度预计会慢一些（推理，未测）。
- `qwen4:35b-a3b` 是唯一有独立证据比现用模型强的（24.7 对 20.1），也已经装好。但它下载 36.98 GB，约是现用的 2.1 倍（36.98 ÷ 17.74 ≈ 2.08），它在本机上实际常驻多少内存也没测。要不要让 Hindsight 改用它，是改 Hindsight 配置的另一个决定，需要你点头，这次没有动。
- 什么情况下要重看：Noema-1.5 或 Atlantic 27B 1.0 出现独立评测分数并超过 Qwen3.8-27B 时。

## 未证实

- `qwen4:35b-a3b` 在本机的常驻内存和解码速度：要拿一次真实调用之后的 `ollama ps` 读数才能确认，这次按只读要求没有加载它。
- AA 分数只读了转载站，没有读 artificialanalysis.ai 原页。
- Noema-1.5 的 GGUF 大小和上下文长度没有查。
