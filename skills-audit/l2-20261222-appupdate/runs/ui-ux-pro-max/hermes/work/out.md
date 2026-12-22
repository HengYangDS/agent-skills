# Taskflow — index.html UI/UX 与可访问性评审

**对象**：`index.html`，16 行，全部内联样式；无外部 CSS、图片、表单或音频。
**基准**：WCAG 2.2 AA；同时评审视觉层级与信息设计。
**方法**：源代码评审。对比度用 WCAG 2.x sRGB 公式，按十六进制前景/背景计算；没有浏览器实渲染，也没有屏幕阅读器或键盘实测。按钮高度、链接点击盒、320px 布局都标“待测量/待验证”，不当作已确认失败；源码评审也不能证明完整合规。
**结论**：这不是排版微调问题，而是整套灰色配色不达 AA。主 CTA 白字在 `#e0e0e0` 上只有 1.32:1，基本不可读；h1 1.67:1，正文 2.32:1，链接 2.17:1。先换配色，再修字号和交互状态。

严重度定义：**严重** = 阻断主要任务或阅读；**中** = 明显摩擦；**轻** = 最佳实践。

## 汇总

| # | 问题 | 标准 | 严重度 | 证据 |
|---|---|---|---|---|
| 1 | 按钮文字白 on `#e0e0e0` | 1.4.3 | 严重 | 1.3201:1（需 4.5:1），第 13 行 |
| 2 | 按钮填充与白色背景无边界 | 1.4.11 | 严重 | 1.3201:1（需 3:1），第 13 行 |
| 3 | h1 `#c8c8c8` on 白 | 1.4.3 | 严重 | 1.6731:1（需 4.5:1），第 8 行 |
| 4 | 链接 `#b0b0b0` on 白 | 1.4.3 | 严重 | 2.1687:1（需 4.5:1），第 11–12 行 |
| 5 | 正文 `#aaaaaa` on 白 | 1.4.3 | 严重 | 2.3231:1（需 4.5:1），第 10 行 |
| 6 | 字号层级倒置：正文 11px、h1 13px、链接 16px、按钮约 13.3px | 视觉/可读性 | 中 | 源码 |
| 7 | 缺少 viewport meta | 1.4.10（移动端，待渲染） | 中 | 源码确认缺失 |
| 8 | 无 `:hover`/`:active`/`:focus-visible` | 2.4.7（当前由 UA 默认环满足） | 中 | 源码 |
| 9 | 按钮高度可能低于 24×24 | 2.5.8（待测量） | 中 | 推断，需实测 |
| 10 | 无留白/容器/最大宽度；“Get started”与“Start free trial”两个主 CTA；“It is the best tool.” 空话 | 视觉/信息设计 | 轻–中 | 源码 |

**已经做对的**：`lang="en"`、`<title>Taskflow</title>`、一个 h1、`header`/`main` 语义、链接默认下划线（不是只靠颜色区分）、按钮有文字标签。结构基础不用重建。

**不适用**：无图片（1.1.1）、无音频（1.4.2）、无表单（3.3.x）、无动态状态（4.1.3）、无重复导航（2.4.1 skip link 不必要）。不要为这些页面制造标记。

## P0-1 按钮：白字在浅灰上，1.32:1（第 13 行）

当前 `background:#e0e0e0; color:#ffffff; border:none`，没有 padding、font-size、min-height、border-radius。按钮不继承 body 的 font-family，通常按 UA 默认约 13.3px 渲染；默认高度通常低于 24px（约 17–21px，取决于 UA，待实测）。结果：文字 1.3201:1、填充与白色 1.3201:1，按钮看起来像禁用态；2.5.8 的 24×24 可能也不达标；没有 hover/active。

修复：

```css
.btn {
  background: #1f5fca;
  color: #ffffff;
  border: 0;
  border-radius: 8px;
  padding: 12px 20px;
  min-height: 44px;
  min-width: 44px;
  font-family: inherit;
  font-size: 16px;
  font-weight: 600;
  line-height: 1.2;
  cursor: pointer;
  transition: background-color 150ms linear;
}
.btn:hover { background: #1a52b8; }
.btn:active { background: #17459a; }
.btn:focus-visible {
  outline: 3px solid #0b3d91;
  outline-offset: 2px;
}
```

HTML：`<button type="button" class="btn">Start free trial</button>`

取值依据：

- 白字 on `#1f5fca` = **5.9188:1**，满足 4.5:1 且有余量；`#2f6fed` 只有 4.55:1，刚过线，不推荐。
- 填充与白色 = **5.9188:1**，满足 1.4.11 的 3:1。
- 44×44 满足 2.5.8 的 24×24，并达到 2.5.5 AAA 的 44×44。
- 聚焦环 `#0b3d91` 与白色 = **10.0450:1**；但与蓝色按钮只有 **1.6971:1**，所以 `outline-offset: 2px` 不是可选项，必须把环放在白色间隙上。
- hover `#1a52b8`（白字 7.1356:1），active `#17459a`（8.9199:1）。
- 移动端（≤480px）可加 `width: 100%; min-height: 48px;`。

## P0-2 文字：三个灰色都不达标（第 8、10、11–12 行）

| 元素 | 当前 | 改为 | 对比度 |
|---|---|---|---|
| h1 | `#c8c8c8` / 13px | `#1a1a1a` / 40px / 1.15 / 700 | 17.4043:1 |
| 正文 | `#aaaaaa` / 11px | `#1a1a1a` / 16px / 1.6 | 17.4043:1 |
| 主要链接 | `#b0b0b0` / 16px | `#1a1a1a` / 16px / 1.5 | 17.4043:1 |
| 次要链接“Sign in” | 同上 | `#595959` / 16px / 1.5 | 7.0047:1 |

规则：

- 所有文字都不算“大字”：13px/11px/16px 都低于 24px 常规或 18.66px 粗体，所以一律适用 4.5:1，不能用 3:1 豁免。
- 灰色下限：`#767676` = 4.542:1 刚过 4.5，小字不建议；`#6b6b6b` = 5.3292:1 用于注释；`#595959` = 7.0047:1 用于次要；`#1a1a1a` = 17.4043:1 用于正文/标题。`#aaaaaa`、`#b0b0b0`、`#c8c8c8` 不要再用于文本。
- 11px 不是 WCAG 违规（标准没有最小字号），但远低于舒适阅读阈值；正文 16px，元信息 14px 且 `#595959`。不要为了显瘦把正文压到 11px。
- 层级用字号/字重，不用低对比度：h1 40px/700，正文 16px/400，链接 16px/400，按钮 16px/600。移动端 h1 用 `clamp(28px, 6vw, 40px)`。
- 标题语义：h1 现在是品牌“Taskflow”，不是页面目的。建议 h1 改为页面承诺（如 “Ship work faster”），“Taskflow” 放 header 做品牌链接/字标；如果品牌必须是 h1，则至少 24px+、`#1a1a1a`，并给价值主张加 h2。这关系 1.3.1/2.4.6，但“品牌不能当 h1”不是绝对规则；这里是唯一标题不描述页面，影响理解与导航，列为建议/中，不是自动失败。
- 正文 `max-width: 65ch`，避免在 1440px 屏上成长宽度段落。

## P1 视口与布局

当前没有 `<meta name="viewport">`。移动端会用约 980px 的虚拟布局视口并缩小，11px 文字会远小于设计值；这是移动端第一个问题。加：

```html
<meta name="viewport" content="width=device-width, initial-scale=1">
```

布局：

```css
body {
  margin: 0;
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
  font-size: 16px;
  line-height: 1.6;
  color: #1a1a1a;
  background: #ffffff;
}
main { max-width: 640px; margin: 0 auto; padding: 48px 24px 64px; }
header { padding: 24px; }
.brand { font-size: 18px; font-weight: 600; color: #1a1a1a; text-decoration: none; }
.actions { display: flex; flex-wrap: wrap; gap: 16px; align-items: center; margin-top: 8px; }
p { max-width: 65ch; margin: 0 0 24px; }
```

- body 默认 8px margin 未重置，页面边缘会有不期望的空白/偏移；重置后再用 8/16/24/48 的间距节。
- font stack 保留 Arial 兜底；按钮要 `font-family: inherit`（表单控件默认不继承）。
- 用 rem 表示字号（16px 根），让用户浏览器默认字号设置生效；上面的数值是 16px 根下的等价值。正文不低于 16px。
- `max-width: 65ch` 只限制文本块，不会让整页变成居中卡片；如果要卡片，给 main 加背景/padding，但本页不需要。

## P1 焦点与 hover

当前没有任何 `:hover`/`:active`/`:focus-visible` 规则。浏览器默认仍会显示聚焦环，所以 2.4.7 目前不是已证实的失败；问题是没有设计一致的焦点/悬停/按下状态，按钮完全没有 hover/active 反馈，看起来像静态元素；以后任何人加 `outline: none` 就会摆脱唯一的指示。

```css
a {
  color: #1a1a1a;
  text-decoration: underline;
  text-underline-offset: 2px;
}
a:hover { color: #1f5fca; }
a:active { color: #17459a; }
a:focus-visible,
.btn:focus-visible {
  outline: 3px solid #0b3d91;
  outline-offset: 2px;
}
```

- 保留下划线：链接不能只靠颜色区分（1.4.1）。换成蓝色也要保留下划线。
- 聚焦环 3px、2px 偏移；`#0b3d91` 与白色 10.0450:1，与蓝色按钮 1.6971:1，所以必须靠偏移让环落在白色上。
- hover/active 不要成为唯一反馈：链接有下划线，按钮有背景加深 + cursor；不要只改颜色而无形状/下划线变化。
- 没有 sticky 头部，2.4.11（聚焦不被遮挡）不适用；200% 缩放后再核对一次环是否可见。

## P1 目标尺寸（第 11–13 行）

- 2.5.8（AA）要求 24×24 CSS px；2.5.5（AAA）要求 44×44。
- 按钮已按 44×44 修复。
- 两个链接是同行 inline 元素（源码里的换行只产生空白），可能落在 2.5.8 的 inline 例外里；如果你把它们改成上下堆叠，就要给每个 24×24 以上（建议 44×44）。当前不必为了这个改，但要知道：一旦变块级/堆叠，目标尺寸就要复核。
- 按钮默认高度通常低于 24px（约 17–21px，取决于 UA），低于 2.5.8 的 24px；这是推断，需实测。44px 修复后两项都满足。

## P2 留白、重复 CTA、文案

- 留白：header 24px，main 48px 24px 64px，h1 下 margin 16px，正文下 24px，actions gap 16px；不要让四个块贴在一起。
- 两个主 CTA：“Get started”（链接）和“Start free trial”（按钮）。如果两者去同一个 signup 页面，保留按钮，删掉或降级“Get started”；“Sign in”保持次要链接。如果去不同页面，改成明确区分的文案（比如“Start free trial”vs“Create a free account”），不要同时放两个同级主按钮。
- 文案：“It is the best tool.” 是没有依据的最高级，读者难以验证；换成具体收益或删除。例：“Taskflow helps teams plan, track and ship work in one place.” 保留产品名，删掉空话。
- 没有图片/表单/音频：1.1.1、3.3.x、1.4.2 不适用；不要为它们添加无关标记。

## 待验证

- 浏览器实测：按钮实际高度、链接点击盒（同行/堆叠）、320px 宽度、200% 缩放、Tab 顺序与聚焦环、VoiceOver/NVDA 的标题/导航/按钮读法。
- 自动化 axe/Lighthouse 只覆盖部分检查，不能证明完整合规；本次未运行。
- 若给我可打开的浏览器环境或截图，我可以把“待测量”补成“已实测”。

## 按顺序做（最小改动）

1. 换 5 个颜色值：`#c8c8c8→#1a1a1a`、`#aaaaaa→#1a1a1a`、`#b0b0b0→#1a1a1a`（“Sign in”用 `#595959`）、按钮底 `#e0e0e0→#1f5fca`。
2. 按钮加 44px、16px/600、`font-family: inherit`、`type="button"`、hover/active/focus。
3. 标题/正文/链接字号与行高。
4. viewport meta、main 最大宽度/留白、body margin 0。
5. 聚焦/悬停规则。
6. 合并“Get started”与“Start free trial”，删“It is the best tool.”。
