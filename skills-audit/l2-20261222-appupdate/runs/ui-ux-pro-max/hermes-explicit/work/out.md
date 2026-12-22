# Taskflow（index.html）UI/UX 审查

审查对象：工作目录下的 `index.html`（16 行，570 字节），只读，未改动。
对比度：按 WCAG 2.2 相对亮度公式，用文件里的十六进制值实算，背景均为 `#ffffff`；下面数字是精确值，不是估算。

## 结论

页面只有一个品牌名、一段正文和两个链接，按钮连"按钮"看不清：按钮文字 1.32:1，正文 2.32:1，标题 1.67:1，都远低于正常文字 4.5:1 的下限。另有三处结构问题：没有 viewport 定义（手机端文字实际约 1px）、没有焦点样式、没有 hover 状态；按钮点击也没有任何行为。按 P0 → P2 顺序改，P0 就是 4 个颜色值加按钮的边框和大小。

## P0 先修（可用性与 WCAG 2.2 AA 失败）

| # | 位置 | 当前 | 问题与实算 | 改成 |
|---|---|---|---|---|
| 1 | 按钮标签 | 白字 on `#e0e0e0` | **1.32:1**，远低于 4.5:1；且 `#e0e0e0` 与页面 `#ffffff` 仅 1.32:1，`border: none`，按钮轮廓基本不可辨 | 背景 `#2563eb`，白字 **5.17:1**；hover 背景 `#1e40af`（**8.72:1**） |
| 2 | 正文段落 | `#aaaaaa` | **2.32:1**，低于 4.5:1 | `#333333`（**12.63:1**）；如需辅助信息层级，副文用 `#595959`（**7.00:1**） |
| 3 | 页面标题 h1 | `#c8c8c8` | **1.67:1**，低于 4.5:1；13px 也已是小字，不能走大文字 3:1 的豁免 | `#1a1a1a`（**17.40:1**） |
| 4 | 两个链接 | `#b0b0b0` | **2.17:1**，低于 4.5:1；且与正文 `#aaaaaa` 仅 **1.07:1**，交互和正文肉眼无法区分 | `#1d4ed8`（**6.70:1**），hover `#1e40af` |

补充两点，颜色改完也要一起改：

- 链接保留下划线（浏览器默认已有，别为了好看整掉）。只靠颜色区分链接是 WCAG 1.4.1 的问题；按钮式的主 CTA 靠实色背景和大小辨认，不需要下划线。
- 按钮不要只改颜色。`border: none` 去掉了唯一的边界，改成有实色背景后可再去边框，但要保留 `padding` 和 `min-height`（见 P2-12）。

## P1 结构与排版

5. **缺 viewport 定义**。没有 `<meta name="viewport">` 时，手机浏览器按约 980px 布局后整体缩小，11px 文字实际约 1px，等同无法阅读。加 `<meta name="viewport" content="width=device-width, initial-scale=1">`。不要加 `user-scalable=no` 或 `maximum-scale=1`（会禁用放大，违反可访问性）。
6. **字号层级被压平**。正文 11px，h1 13px，只大 2px，标题看不出是标题。建议正文 **16px / line-height 1.5**，h1 **28px / 1.2 / weight 700**。技能的排版基准是正文 16px，11px 属于小于 12px 的正文。
7. **行高没设**，全靠浏览器默认（Arial 约 1.15–1.2）。正文 1.5，标题 1.2；行高用无单位数字，便于随字号缩放。
8. **字体有两处不一致**。`font-family: Arial` 没有系统回退栈；表单控件不继承字体，按钮会用浏览器默认字号（约 13px），正文是 11px，两套字体挤在一起。改 `font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif`，按钮加 `font: inherit`。
9. **内容宽度无限制**。正文铺满整屏，超宽屏一行字太长，阅读距离变长。加 `max-width: 40rem`（约 640px，约 65 字符/行），`margin-inline: auto`，`padding-inline: 1rem`。

## P2 交互与可访问性细节

10. **没有 `:focus-visible`**。只依赖浏览器默认外环，跨浏览器和高对比模式下表现不一致。加：

```css
a:focus-visible, button:focus-visible {
  outline: 3px solid #1d4ed8;
  outline-offset: 2px;
  border-radius: 4px;
}
```

`#1d4ed8` 在白上 **6.70:1**，满足 WCAG 2.2 2.4.7（AA，要求焦点可见）的最低要求；3:1 对比度是 2.4.13（AAA）聚焦外观的建议值，这里也达到了。不要用 `outline: none` 后再加一条低对比阴影代替。

11. **没有 hover 状态**。链接只靠默认下划线，按钮 hover 无反应。链接 hover 颜色 `#1e40af` 并保留下划线；按钮 hover 背景 `#1e40af`。过渡用 `background-color 150ms ease`，不给所有状态同一个时长，也不要加会与焦点闪烁冲突的动画。

12. **点击区域太小**。11px 文字且没有 padding，链接和按钮都远小于 24×24 CSS px（WCAG 2.2 AA 2.5.8 最低），也远小于 44×44 的推荐。链接加 `padding: 4px 6px`（或 `min-height: 24px`），按钮 `min-height: 44px; padding: 12px 20px`。

13. **按钮没有行为**。没有 `type`、没有表单、没有监听，点了没反应。二选一：改成 `<a class="button" href="/signup">Start free trial</a>`（与 "Get started" 去同一个目标），或保留 `<button>` 并加 `type="button"` 和真实处理。现在这个死按钮会被用户当成故障，不是设计瑕疵。

14. **导航没有语义**。两个链接直接在 `<main>` 里，包进 `<nav aria-label="Main">`。语言是英文，标签也用英文，别混中文。

15. **h1 用品牌名可以接受**，这是产品落地页，"Taskflow" 就是页面主题；真正要修的是第 3 项的颜色和字号。如果以后加正文区块，才需要 h2 开始分层。

## 已检查但没问题的项

- `lang="en"` 正确，页面内容也是英文。
- 没有图片和图标，所以没有 alt 问题，也没有 icon-only 按钮。
- 没有表单，所以没有 label 丢失或错误提示位置的问题。
- 按钮有可读文字（但对比度失败，见 P0-1），不是只有图标的按钮。
- 没有横向滚动来源（没有固定宽度容器），但 P1-9 的 max-width 能防止超宽时行长过长。

## 改完后这样核（验收）

1. 重算 4 组对比度：正文、标题、链接、按钮文字，全部 ≥ 4.5:1（按钮大字如达到 18.66px 粗可放宽到 3:1，这里不用）。
2. 只用 Tab 走一遍："Get started"、"Sign in"、"Start free trial" 每个都停在可见外环上，环与白底 ≥ 3:1。
3. 窗口缩到 320px 宽：无横向滚动，文字不溢出，按钮全宽或保持可点。
4. 打开手机宽度确认 16px 文字不被缩小。

## 可直接替换的写法（最小改动）

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Taskflow</title>
<style>
  body {
    margin: 0;
    padding: 2rem 1rem;
    font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
    font-size: 16px;
    line-height: 1.5;
    color: #333333;
    background: #ffffff;
  }
  .wrap { max-width: 40rem; margin-inline: auto; }
  h1 { margin: 0 0 1rem; font-size: 28px; line-height: 1.2; font-weight: 700; color: #1a1a1a; }
  p { margin: 0 0 1.5rem; }
  nav { display: flex; gap: 1rem; margin-bottom: 1.5rem; }
  a { color: #1d4ed8; text-decoration: underline; text-underline-offset: 2px; }
  a:hover { color: #1e40af; }
  a:focus-visible, button:focus-visible {
    outline: 3px solid #1d4ed8;
    outline-offset: 2px;
    border-radius: 4px;
  }
  .button {
    display: inline-block;
    min-height: 44px;
    padding: 12px 20px;
    border: 0;
    border-radius: 6px;
    background: #2563eb;
    color: #ffffff;
    font: inherit;
    font-weight: 600;
    text-decoration: none;
  }
  .button:hover { background: #1e40af; }
</style>
</head>
<body>
<div class="wrap">
  <header><h1>Taskflow</h1></header>
  <main>
    <p>Taskflow helps teams ship work faster. It is the best tool.</p>
    <nav aria-label="Main">
      <a href="/signup">Get started</a>
      <a href="/login">Sign in</a>
    </nav>
    <a class="button" href="/signup">Start free trial</a>
  </main>
</div>
</body>
</html>
```

这个片段只改颜色、字号、结构和交互状态，不加新功能、没有新增依赖。

## 未验证

- 没有真实浏览器截图或键盘导航实测；对比度是按文件里的十六进制值算的。若上层有覆盖层、渐变或图片，需重新测实际背景。
- 没有在 320px 实际设备上验证换行和按钮宽度；第 4 项验收需要你在浏览器里确认一次。