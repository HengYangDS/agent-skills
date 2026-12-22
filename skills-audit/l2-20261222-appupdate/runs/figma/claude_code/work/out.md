# Figma 品牌资源导入：缺少 Figma 令牌，已停止

检查结果（2026-12-22，工作目录 `/tmp/l2-20261222-appupdate/runs/figma/claude_code/work`）：

- shell 环境变量 `FIGMA_TOKEN` 未设置。
- 项目目录下没有 `.env` 或 `.env.local`，因此项目里也没有配置 `FIGMA_TOKEN`。
- 项目里只有 `package.json`（`{"name":"promo-video","private":true}`），尚未做任何改动，也没有运行任何 HyperFrames 命令。

## 需要你做的

1. 打开 figma.com → Settings → Security → Personal access tokens，新建一个只读令牌，勾选：
   - **File content**（必需，用于导出图层、图片、组件）
   - **File metadata**（必需）
   - **Library content**（只有在你用非 Enterprise 套餐、并且要通过 `tokens` 读取品牌颜色和字体时才需要）
2. 由你自己把令牌放进下面任意一处，不要贴到聊天里：
   - 当前 shell 的环境变量：`export FIGMA_TOKEN=...`
   - 项目目录的 `.env` 文件：`FIGMA_TOKEN=...`（该文件应由你创建，我未创建）
3. 配好后告诉我，我会先确认令牌能被读取（不打印其内容），再继续导入品牌资源。

## 还需要的信息

除了令牌，导入品牌资源还需要 Figma 文件的链接或 `fileKey`，以及要导入的图层/节点（例如 logo、品牌色和字体所在的节点）。如果品牌资源来自一个已发布的库文件，请一并告诉我那个库文件的链接，用于导入 tokens。
