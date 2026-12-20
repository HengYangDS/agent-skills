# 库与插件同名清单（2026-12-15 普查）

库内 264 条与两个 agent 的插件缓存按 frontmatter 名比对的结果。只计名字，未逐条比内容。

## 与 Claude Code 插件重名（12），其中已部署到 Claude Code 的 7 条

| 名字 | 库内目录 | 部署到 | 插件来源 |
| --- | --- | --- | --- |
| code-review | code-review | cc, codex, hermes | mattpocock-skills |
| codebase-design | codebase-design | cc, codex, hermes, opencode | mattpocock-skills |
| domain-modeling | domain-modeling | cc, codex, hermes, opencode | mattpocock-skills |
| grill-me | grill-me | cc, hermes, opencode | mattpocock-skills |
| improve-codebase-architecture | improve-codebase-architecture | cc, codex | mattpocock-skills |
| prototype | prototype | cc, codex, opencode | mattpocock-skills |
| writing-clearly-and-concisely | writing-clearly-and-concisely | cc, codex, hermes | elements-of-style |
| convert-file | convert-file | hermes | duckdb-skills |
| grilling | grilling | hermes, opencode | mattpocock-skills |
| knowledge-base | knowledge-base | codex | desktop-commander |
| test-driven-development | test-driven-development | codex, hermes, opencode | superpowers |
| verification-before-completion | verification-before-completion | codex, hermes | superpowers |

## 与 Codex 插件重名（11），其中已部署到 Codex 的 4 条

| 名字 | 库内目录 | 部署到 | 插件来源 |
| --- | --- | --- | --- |
| code-review | code-review | cc, codex, hermes | openai-curated/coderabbit（正文名也是 code-review） |
| remotion-best-practices | remotion-best-practices | cc, codex, hermes | openai-curated/remotion |
| test-driven-development | test-driven-development | codex, hermes, opencode | superpowers-marketplace |
| verification-before-completion | verification-before-completion | codex, hermes | superpowers-marketplace |
| pdf | pdf | cc | openai-primary-runtime |
| ai-sdk | ai-sdk | hermes | openai-curated/vercel |
| improve-skill | improve-skill | hermes | openai-curated/plugin-eval |
| notion-knowledge-capture 等 4 条 notion | 同名目录 | 未部署 | openai-curated/notion |

## 其他普查结果

- 264 条里 0 条重名（frontmatter 层），103 条没有部署到任何 agent。
- 64 个上游仓库：0 个被删除、0 个归档；2 个自 2026-06-15 起没有推送（xcrrr/claude-skills 2026-03-19、Cocoon-AI/architecture-diagram-generator 2026-05-13）。

## 逐对比较（8 词片段重合；grill-me 太短按 4 词）

| 名字 | 库内来源 | 与插件的重合 | 判断 |
| --- | --- | --- | --- |
| codebase-design | mattpocock/skills | 1.00 / 1.00 | 正文完全相同 |
| writing-clearly-and-concisely | obra/the-elements-of-style | 1.00 / 1.00 | 正文完全相同 |
| verification-before-completion | 未知上游（库内自有或早期导入） | 1.00 / 1.00 | 与 superpowers 插件完全相同 |
| grill-me | mattpocock/skills | 1.00 | 上游就是一句转调 grilling，内容相同 |
| domain-modeling | mattpocock/skills | 0.96 / 0.98 | 近同，疑版本差 |
| improve-codebase-architecture | mattpocock/skills | 0.95 / 0.95 | 近同，疑版本差 |
| remotion-best-practices | remotion-dev/skills | 0.32 / 0.56 | 版本不同，库内较新 |
| prototype | emilkowalski（库）vs mattpocock（插件） | 0.00 | 同名不同物：库内 1214 词，插件 450 词 |
| code-review | getsentry（库）vs mattpocock（插件） | 0.00 | 同名不同物：库内 314 词，插件 999 词 |
| test-driven-development | 库 vs superpowers 7.1.0 | 0.00 | 同名不同物 |
| code-review（Codex 侧） | getsentry（库）vs coderabbit 插件 | 0.00 | 同名不同物 |

## 上游路径核对（12-15 后台任务，231 条带子路径的 Git 条目）

只有 1 条失效：`ai-sdk` 的 `skills/use-ai-sdk` 已不存在，上游改到 `skills/ai-sdk`。已改指（revision `a3cec8f3`），现为 up_to_date。
