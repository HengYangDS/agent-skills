const css = `
.btn {
  background: #111;
  color: #fff;
  padding: 12px 20px;
  border: 0;
  border-radius: 8px;
  font: inherit;
  cursor: pointer;
  touch-action: manipulation;
  -webkit-tap-highlight-color: transparent;
  transition: transform 160ms cubic-bezier(0.23, 1, 0.32, 1),
    background-color 150ms ease;
}
@media (hover: hover) and (pointer: fine) {
  .btn:hover { background-color: #2a2a2a; }
}
.btn:active {
  transform: scale(0.97);
  transition-duration: 100ms;
}
.btn:focus-visible {
  outline: 2px solid #111;
  outline-offset: 2px;
}
@media (prefers-reduced-motion: reduce) {
  .btn { transition: background-color 150ms ease; }
  .btn:active { transform: none; background-color: #000; }
}
`;

export function Button({ children, onClick }: { children: React.ReactNode; onClick: () => void }) {
  return (
    <>
      <style>{css}</style>
      <button type="button" className="btn" onClick={onClick}>
        {children}
      </button>
    </>
  );
}
