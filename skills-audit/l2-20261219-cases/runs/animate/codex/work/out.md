# Save feedback

- **Toast curve — `ease` in both directions:** The toast picks up speed gently and settles without a bounce, so the confirmation doesn't compete with the button.
- **Slide and fade — 400 ms each way:** Moving one toast height at the same pace as the fade keeps the word readable as it settles and lets it leave along the same path.
- **Dismissal — 3 seconds from the last click:** A single word needs only a glance, and restarting the timer keeps an earlier click from dismissing a newer confirmation.
- **Button press — 160 ms, `cubic-bezier(0.23, 1, 0.32, 1)`:** The sharp start makes the press feel immediate; the short tail softens the release.
- **Reduced motion — 400 ms `ease` fade only:** Removing the slide and button scale preserves the confirmation without moving anything.
