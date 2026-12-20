# Button interaction review

`Button.tsx` gives every animatable change half a second to settle. It defines no hover style, so the snippet alone cannot explain the flicker. The revision keeps the pointer target still and changes only the surface inside it.

| Before                        | After                                                                 | Why                                                                                                                      |
| ----------------------------- | --------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| `transition: all 0.5s`        | 120 ms `ease` for opacity and 140 ms ease-out for transform           | Only the two feedback properties animate. Most of the scale change happens early, and a quick release reverses smoothly. |
| No explicit hover state       | A light tint on `:hover` only for a fine pointer that supports hover  | The edge stays put under the pointer. Touch-first devices skip the hover effect.                                         |
| No explicit press feedback    | `:active` strengthens the tint and scales the inner surface to `0.97` | Pressing near the edge still leaves the pointer inside the button. The stronger tint also works without movement.        |
| Browser-default focus styling | A 3 px blue `:focus-visible` outline with a 3 px gap                  | The gap separates the ring from the dark fill. Keyboard focus and press feedback appear immediately.                     |
| Browser-default cursor        | `cursor: pointer` on the button                                       | The whole target signals that it is clickable.                                                                           |
| No motion preference check    | Enable scaling only under `prefers-reduced-motion: no-preference`     | Reduced motion keeps the tint and focus ring without changing the button’s size.                                         |

## Button.tsx

The component keeps the original props and native form behavior. Place the stylesheet beside it.

```tsx
import type { ReactNode } from "react";
import "./Button.css";

type ButtonProps = {
  children: ReactNode;
  onClick: () => void;
};

export function Button({ children, onClick }: ButtonProps) {
  return (
    <button className="action-button" onClick={onClick}>
      <span>{children}</span>
    </button>
  );
}
```

## Button.css

The white overlay sits behind the label. Fading it lightens the dark fill while keeping the text fully opaque. The button itself owns hover, focus and clicks.

```css
.action-button {
  padding: 0;
  border: 0;
  border-radius: 8px;
  background: transparent;
  color: #fff;
  font: inherit;
  cursor: pointer;
}

.action-button:focus-visible {
  outline: 3px solid #2563eb;
  outline-offset: 3px;
}

.action-button > span {
  display: block;
  position: relative;
  isolation: isolate;
  padding: 12px 20px;
  border-radius: inherit;
  background: #111;
}

.action-button > span::before {
  content: "";
  position: absolute;
  inset: 0;
  z-index: -1;
  border-radius: inherit;
  background: #fff;
  opacity: 0;
  pointer-events: none;
}

.action-button:not(:focus-visible) > span::before {
  transition: opacity 120ms ease;
}

@media (hover: hover) and (pointer: fine) {
  .action-button:hover > span::before {
    opacity: 0.1;
  }
}

.action-button:active > span::before {
  opacity: 0.2;
}

@media (prefers-reduced-motion: no-preference) {
  .action-button:not(:focus-visible) > span {
    transition: transform 140ms cubic-bezier(0.23, 1, 0.32, 1);
  }

  .action-button:active:not(:focus-visible) > span {
    transform: scale(0.97);
  }
}
```

## Check in the page

Hold the pointer just inside an edge, press, then release. The tint should settle once per state and the click should fire once. If it still flickers, inspect the page’s matched hover rules and watch whether the button or a parent moves under the pointer.

Tab to the button and press Space. The ring should stay in place and the tint should change immediately. With reduced motion enabled, a pointer press should change only the tint.
