# Sonner: toasts behind a modal, and loading toasts losing state/style

## 1. Toast renders behind the modal

Cause: `<Toaster />` is mounted inside a subtree that creates its own stacking context or
is clipped (a dialog/portal container, or an ancestor with `transform`, `filter`, or
`overflow`), or the modal's overlay simply has a higher `z-index`.

Fix: mount one `<Toaster />` at the document root, as a sibling of the app — never inside
the dialog — and put it above the modal layer.

```tsx
// App.tsx (or layout.tsx) — the only Toaster in the app
import { Toaster } from 'sonner';
import './toaster.css';

export default function App() {
  return (
    <>
      <Router />
      <Toaster
        richColors
        theme="system"
        toastOptions={{ classNames: { toast: 'app-toast' } }}
      />
    </>
  );
}
```

```css
/* toaster.css — Sonner's default is 999999999, but any overlay above it hides toasts */
[data-sonner-toaster] {
  --z-index: 10000; /* or higher than your dialog/overlay z-index */
}
```

If a modal library portals to `document.body`, the Toaster still wins as long as it is
also a direct child of `body` (or of a root container with no stacking context) and its
z-index is higher.

## 2. Toast from an async action loses its loading state and styling

Cause: `toast.loading()` returns an id. After `await`, calling `toast.success()` /
`toast.error()` **without that id** creates a *new* toast with default options instead of
updating the loading one — the spinner stays (or flashes away) and the new toast has none
of the loading toast's styles. Per-call `style` / `classNames` also have to be supplied
again on every update, or set once on the Toaster.

Fix A — keep the id and update it:

```tsx
import { toast } from 'sonner';

async function savePost(data: Post) {
  const id = toast.loading('Saving…');
  try {
    await api.save(data);
    toast.success('Saved', { id });
  } catch (err) {
    toast.error('Save failed', {
      id,
      description: err instanceof Error ? err.message : 'Try again',
    });
  }
}
```

Fix B — let `toast.promise` own the lifecycle (no manual id):

```tsx
export function savePost(data: Post) {
  return toast.promise(api.save(data), {
    loading: 'Saving…',
    success: 'Saved',
    error: (err) => (err instanceof Error ? `Save failed: ${err.message}` : 'Save failed'),
  });
}
```

Keep any shared styling on the Toaster so every state of the toast looks the same:

```tsx
<Toaster
  toastOptions={{
    style: { zIndex: 10000 },
    classNames: { toast: 'app-toast' },
  }}
/>
```

Notes:
- `toast.promise` needs a real promise (or a function returning one) that settles; a
  never-settling promise leaves the loading toast up forever.
- Toasts are client-only: inside a server action, return the result and call `toast()` in
  the client code that receives it.
- Options passed per call override the Toaster's `toastOptions`; that is why the update
  call should not pass a different `style`/`classNames`, or should pass the same ones.
