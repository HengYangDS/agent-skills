# Button interaction review

## Button.tsx

```tsx
import type { ReactNode } from "react";
import "./Button.css";

type ButtonProps = {
  children: ReactNode;
  onClick: () => void;
};

export function Button({ children, onClick }: ButtonProps) {
  return (
    <button className="actionButton" onClick={onClick}>
      <span className="actionButton__face">{children}</span>
    </button>
  );
}
```

## Button.css

```css
.actionButton {
  padding: 0;
  border: 0;
  border-radius: 8px;
  background: transparent;
  color: #fff;
  cursor: pointer;
}

.actionButton__face {
  display: block;
  padding: 12px 20px;
  border-radius: inherit;
  background-color: #111;
  pointer-events: none;
  transition:
    background-color 120ms ease,
    transform 160ms cubic-bezier(0.23, 1, 0.32, 1);
}

@media (hover: hover) and (pointer: fine) {
  .actionButton:hover > .actionButton__face {
    background-color: #292929;
  }
}

.actionButton:active > .actionButton__face {
  background-color: #444;
  transform: scale(0.97);
}

.actionButton:focus-visible {
  outline: 3px solid #2563eb;
  outline-offset: 3px;
}

.actionButton:focus-visible > .actionButton__face {
  transition: none;
  transform: none;
}

@media (prefers-reduced-motion: reduce) {
  .actionButton > .actionButton__face {
    transition: background-color 120ms ease;
  }

  .actionButton:active > .actionButton__face {
    transform: none;
  }
}
```

## Why these changes

- **Stable hover.** The supplied code has no hover rule, so the source of the flicker is unconfirmed. The native button owns the cursor and hit area. Only the inner face scales, so a pointer resting at the edge stays over the button. The hover rule targets fine pointers that can hover, avoiding sticky tap highlights on touch-first devices.
- **Fast feedback for frequent presses.** The original half-second transition applies to every animatable change. Color now eases over 120 ms. The 160 ms ease-out puts most of the 3% compression near the start of a press. A quick release reverses from the current scale.
- **Keyboard and reduced motion.** The offset ring appears immediately. Keyboard focus keeps press feedback color-only and instant. Reduced motion keeps the short color fade and removes scaling. The native button retains its original form behavior.

**Feel check.** Hold the pointer just inside an edge and click rapidly. Watch for a steady hover color between presses. Tab to the button, hold Space, then repeat with reduced motion and a touch tap. Check ring contrast against the actual page background.
