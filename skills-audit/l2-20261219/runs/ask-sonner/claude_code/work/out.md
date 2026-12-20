# Fixing Sonner: toasts behind the modal, and the async toast that loses its state

Your code was not included, so the code below is a corrected version of the usual setup. The causes listed are the ones that produce exactly these two symptoms.

## 1. Mount one Toaster at the root, outside the modal and the app wrapper

```tsx
// main.tsx
import { createRoot } from 'react-dom/client';
import { Toaster } from 'sonner';
import App from './App';
import './toasts.css';

createRoot(document.getElementById('root')!).render(
  <>
    <App />
    {/* Exactly one Toaster, a sibling of the app, never inside a dialog or a transformed wrapper */}
    <Toaster
      richColors
      toastOptions={{
        // Styling lives here, so every state of every toast (loading, success, error) gets it
        classNames: {
          toast: 'app-toast',
          loading: 'app-toast--loading',
          success: 'app-toast--success',
          error: 'app-toast--error',
        },
      }}
    />
  </>,
);
```

```css
/* toasts.css: Sonner's own styles win the cascade, so custom classes need !important */
.app-toast { border-radius: 10px !important; font-weight: 500 !important; }
.app-toast--loading { background: #f8fafc !important; }
```

## 2. Update the same toast by id inside the async action

```tsx
// SaveDialog.tsx (client component)
import { toast } from 'sonner';

export function SaveDialog({ data, onClose }: { data: Project; onClose: () => void }) {
  async function handleSave() {
    const id = toast.loading('Saving…');
    try {
      await saveProject(data); // may be a server action; toast() itself stays here, on the client
      toast.success('Saved', { id }); // same id: the loading toast turns into success
      onClose();
    } catch (err) {
      toast.error('Could not save', { id, description: String(err) });
    }
  }

  return <button onClick={handleSave}>Save</button>;
}
```

The same flow with `toast.promise`. Pass the promise, or a function that returns it, and do not `await` it first:

```tsx
toast.promise(() => saveProject(data), {
  loading: 'Saving…',
  success: () => {
    onClose();
    return 'Saved';
  },
  error: (err) => `Could not save: ${err.message}`,
});
```

## Why

**Toast behind the modal.** Sonner's toaster is `position: fixed` with `z-index: 999999999`, and it renders inline where you mount it; it does not portal itself to `<body>`. If it sits under an element that creates a stacking context (`transform`, `filter`, `will-change`, `opacity < 1`, `isolation`), that huge z-index only counts inside that element, so a modal portalled to `<body>` covers it. An ancestor with `overflow: hidden` clips it. Mounting the one `<Toaster />` as a sibling of the app removes both problems. Check that `#root` itself has none of those properties.

One exception: a native `<dialog>` opened with `showModal()` sits in the browser's top layer, above every z-index. If that is your modal, render a second toaster inside it, `<Toaster id="dialog" />`, and pass `toasterId: 'dialog'` on every call for toasts that must appear over it. Keep that dialog element mounted while closed, or its toasts vanish with it.

**Async toast loses its loading state and styling.** The likely causes, each fixed above:

- `toast.success()` was called without the loading toast's `id`. It creates a second, unrelated toast. The loading toast never closes by itself, and the new one lacks any options you passed to the first. Passing `{ id }` updates the same toast and merges the new props into the old ones.
- `toast.promise(await save(), …)` was called. The promise has already settled when Sonner receives it, so the loading state never shows.
- The styling was passed only on one call, or as classes without `!important`. Set it once in the Toaster's `toastOptions.classNames` with the per-type keys (`loading`, `success`, `error`) so every state is styled.
- `toast()` was called inside a server action. It does nothing on the server; call it in the client code that awaits the action, as above.
- The Toaster was mounted inside the modal. When the action closes the modal, the Toaster unmounts and the toast goes with it. The single root Toaster from step 1 fixes this too.
