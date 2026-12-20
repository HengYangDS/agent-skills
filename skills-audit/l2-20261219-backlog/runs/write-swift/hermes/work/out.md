# Todo list with Swift 6 strict concurrency

- **Model**: `Todo` is a `struct` with `let`/`var` value properties, so copies are independent and the compiler infers `Sendable`. `id` is a `UUID`, so identity does not depend on mutable fields.
- **Service**: `TodoService: Sendable` exposes one `async throws` method returning `[Todo]`. A conforming type can be an `actor`, a struct with no shared state, or a `@MainActor` type; the returned array is a sendable value, so nothing mutable crosses back.
- **View model**: `TodoViewModel` is `@MainActor @Observable`, so all of its state (`todos`, `isLoading`, `errorMessage`) is read and written only on the main actor. The `await` on the service suspends the main actor without blocking it, and the result is assigned back on the main actor. `private(set)` keeps the UI from mutating state directly.
- **No data races**: there is no shared mutable reference state anywhere. Cancellation is not handled; the task that calls `load()` can be cancelled, but `load()` does not check it.
