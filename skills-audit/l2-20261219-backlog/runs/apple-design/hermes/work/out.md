# iOS 风格底部弹层：修订后的 CSS

## 改后的样式

```css
/* 弹层外壳只负责外观与状态取值；拖拽、速度、弹簧和边界橡皮筋由 JS 按 Pointer Events 驱动。 */
.sheet {
  position: fixed;
  inset: auto 0 0 0;
  height: min(60vh, 100%);         /* 老浏览器回退 */
  height: min(60dvh, 100%);        /* dvh 跟随动态工具栏收放 */
  max-height: calc(100dvh - env(safe-area-inset-top, 0px));
  display: flex;
  flex-direction: column;
  overflow: hidden;

  /* 材质：半透明底 + 模糊 + 提饱和，顶部圆角与投影给出层次 */
  background: rgba(242, 242, 247, 0.78);
  -webkit-backdrop-filter: blur(30px) saturate(180%);
  backdrop-filter: blur(30px) saturate(180%);
  border-radius: 22px 22px 0 0;
  box-shadow: 0 -1px 0 rgba(0, 0, 0, 0.08), 0 -10px 30px rgba(0, 0, 0, 0.12);

  /* 安全区：底部 Home 指示条内边距，顶部不顶到状态栏 */
  padding-bottom: env(safe-area-inset-bottom, 0px);
  padding-top: env(safe-area-inset-top, 0px);

  /* 手势面：不让浏览器滚动/缩放抢走拖拽，滚动也不穿透到背后页面 */
  touch-action: none;
  overscroll-behavior: contain;

  /* 可中断运动：只走合成层，且不给 transform 加 CSS transition。
     位置取自 --sheet-y，静止态由类切换，拖动中由 JS 写内联值。 */
  transform: translate3d(0, var(--sheet-y, 100%), 0);
  will-change: transform;
}

.sheet.open   { --sheet-y: 0; }
.sheet.closed { --sheet-y: 100%; }

/* 遮罩：只做透明度过渡，不参与拖拽 */
.sheet-scrim {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.35);
  opacity: 0;
  transition: opacity 200ms ease;
  pointer-events: none;
}
.sheet.open ~ .sheet-scrim { opacity: 1; pointer-events: auto; }

@media (prefers-color-scheme: dark) {
  .sheet {
    background: rgba(28, 28, 30, 0.78);
    box-shadow: 0 -1px 0 rgba(255, 255, 255, 0.12), 0 -10px 30px rgba(0, 0, 0, 0.5);
  }
}

/* 降低透明度：改成不透明底，去掉模糊 */
@media (prefers-reduced-transparency: reduce) {
  .sheet {
    background: #f2f2f7;
    -webkit-backdrop-filter: none;
    backdrop-filter: none;
  }
}

/* 提高对比度：近实底色 + 明确边线 */
@media (prefers-contrast: more) {
  .sheet {
    background: #ffffff;
    border-top: 1px solid #000000;
  }
}

/* 降低动态效果：CSS 侧不提供任何位移动画；JS 读同一媒体查询，
   拖拽仍跟手，但松手后无回弹、无过冲，直接落到目标位（或短淡入）。 */
@media (prefers-reduced-motion: reduce) {
  .sheet-scrim { transition-duration: 1ms; }
}
```

配套 JS 合同（CSS 做不到的部分）：

- 拖拽用 Pointer Events + `setPointerCapture`，`pointermove` 时把位移写进 `style.setProperty('--sheet-y', …)`，1:1 跟手，保留抓取偏移。
- 松手时用最后几个事件的位移/时间求速度，按 `project(v) = current + (v/1000)·0.998/(1−0.998)` 投影落点，再选最近的停靠位。
- 到边界（顶部或收起位之外）不硬停，用橡皮筋 `(o·d·0.55)/(d+0.55·|o|)` 压缩过量位移。
- 动画由弹簧库从当前屏幕值与当前速度起算，可被再次按下打断，速度连续传递；不要把 `transform` 交回 CSS transition。
- `prefers-reduced-motion` 成立时把阻尼设为 1、不做过冲（或改用淡出），`prefers-reduced-transparency` 时不做模糊。

## 这样改的原因

- **可中断的弹簧拖拽**：原样式用 `transition: transform 0.3s ease` 在 `.open/.closed` 间切换，固定时长、固定曲线，抓到中途会跳变，也接不上手指速度。CSS transition 只在目标值上播放，不携带速度、不可重定向。所以变换不再交给 CSS 过渡，改由 `--sheet-y` 单一变量提供当前值，JS 用 `requestAnimationFrame` 驱动的弹簧从屏幕上的现值和释放速度起算，任何时刻都能重新抓住。
- **边界橡皮筋**：位移被压在 `--sheet-y` 这个单一输入上，JS 在边界外对过量位移应用渐减函数，拖得越远越难拉动，CSS 无需感知；`overscroll-behavior: contain` 与 `touch-action: none` 防止浏览器自己的滚动/缩放回弹掺进来。
- **半透明材质**：`rgba` 底加 `backdrop-filter: blur() saturate()`，内容能从下面透出来，顶部圆角和单向投影让它像浮在页面上的一层材料，而不是白盒子。深色模式单独给低亮底色；`prefers-reduced-transparency: reduce` 时去掉模糊换成实色，`prefers-contrast: more` 时加实色底与边线，文字始终可读。
- **安全区**：`padding-bottom: env(safe-area-inset-bottom)` 让内容不压 Home 指示条，`padding-top` 与 `max-height` 用 `env(safe-area-inset-top)` 避免刘海/状态栏遮挡；高度改用 `dvh`（附 `vh` 回退）以随移动浏览器的动态工具栏伸缩。
- **降低动态效果**：`prefers-reduced-motion: reduce` 时不提供任何位移过渡，遮罩淡入缩到 1ms；拖拽直接跟手这一直接操作保留，松手后不做弹簧过冲，符合「减少动态不等于没有反馈」。CSS 的 `will-change: transform` 与 `translate3d` 保证动画只在合成层上进行。
