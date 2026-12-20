# Keep Sonner above the modal and preserve the saving state

In a client-rendered React app, wrap `<App />` once in `<AppRoot>`. Move your existing toaster here so it stays mounted when the modal closes.

```jsx
import { createPortal } from "react-dom";
import { Toaster, toast } from "sonner";

export function AppRoot({ children }) {
  return (
    <>
      {children}
      {createPortal(
        <Toaster
          richColors
          toastOptions={{ style: { borderRadius: "12px" } }}
        />,
        document.body,
      )}
    </>
  );
}

export function SaveButton({ save }) {
  function handleSave() {
    toast.promise(save(), {
      loading: "Saving…",
      success: "Saved",
      error: "Couldn’t save. Please try again.",
    });
  }

  return (
    <button type="button" onClick={handleSave}>
      Save
    </button>
  );
}
```

**Modal layering.** The portal escapes clipping and stacking contexts created by app containers with `overflow`, `transform`, or `filter`. If your CSS overrides Sonner’s stacking order, set `style={{ zIndex: 1100 }}` on `<Toaster>` for a modal at `1000`.

**Native dialog.** A `<dialog>` opened with `showModal()` sits above every document `z-index`. If the button is inside it, you can change the handler to `handleSave(event)` and call `event.currentTarget.closest("dialog").close()` before saving. If it must stay open, render the status inside the dialog.

**Async state and styling.** Use `<SaveButton save={saveChanges} />` with a function that rejects on failure. Even for a server action, call `toast.promise` in the client click handler. Pass the pending promise before awaiting it so Sonner can show the spinner and update the same toast on success or failure. Put shared styles in `toastOptions.style` so they survive both transitions. `richColors` adds distinct success and error colors.
