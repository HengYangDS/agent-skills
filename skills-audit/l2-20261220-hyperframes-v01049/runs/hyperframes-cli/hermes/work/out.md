# HyperFrames CLI：q4-card 脚手架、compositions 与 check

工作目录：`/private/tmp/l2-20261220j/runs/hyperframes-cli/hermes/work`
CLI：`/opt/homebrew/bin/hyperframes` v0.10.49

## 1. 创建项目

```sh
hyperframes init q4-card --skip-skills --non-interactive
```

结果（退出码 0）：

```
Created q4-card/
  AGENTS.md
  CLAUDE.md
  hyperframes.json
  index.html
  meta.json
  package.json
```

## 2. 列出合成

```sh
cd q4-card && hyperframes compositions
```

结果（退出码 0）：

```
◇  q4-card — 1 composition

   main   10.0s   1920×1080   1 element
```

## 3. 运行检查

```sh
cd q4-card && hyperframes check --json
```

结果（退出码 0，`"ok": true`）：

| 步骤 | ok | 错误 | 警告 | 信息 | 说明 |
| --- | --- | --- | --- | --- | --- |
| lint | true | 0 | 0 | 0 | 扫描 1 个文件 |
| runtime | true | 0 | 0 | 0 | 无发现 |
| layout | true | 0 | 1 | 0 | `sweep_static`：Nothing on screen moved under seek.（空白模板本身没有动画） |
| motion | true | 0 | 0 | 0 | 无发现 |
| contrast | true | 0 | 0 | 0 | 无发现 |
| craft | true | 0 | 0 | 0 | 80 个采样 |
| audio | true | 0 | 0 | 1 | `audio_none`：The film has no sound: no clip in it plays audio. |

报告保存在 `q4-card/.hyperframes/artifacts/checks/4cce7391-f270-4f5f-8486-064755fd15f1.json`。

附：本次运行的 `_meta` 提示有新版本 HyperFrames CLI 0.10.56（当前 0.10.49），未升级。
