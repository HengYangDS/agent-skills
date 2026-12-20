# Todo list: model and view model

`Todo.swift` holds three pieces:

- `Todo`: a `nonisolated` struct that is `Identifiable`, `Hashable` and `Sendable`. It is a value, so copies cross actors without shared state.
- `TodoService`: a `Sendable` protocol with one requirement, `fetchTodos() async throws -> [Todo]`. Conformers decide where their work runs.
- `TodoListViewModel`: a `@MainActor @Observable` final class. Its single `State` enum (`idle`, `loading`, `loaded`, `failed`) replaces separate loading, items and error properties, so invalid combinations cannot be written. `load()` checks and sets `.loading` before its only `await`, so a second call during a load does nothing.

Checked with Swift 6.4.4 in Swift 6 language mode, by piping the file plus a stub service through `swift -`: three runs, default isolation `nonisolated` and `MainActor` with `NonisolatedNonsendingByDefault` on, and plain Swift 6 mode with neither flag. It built with no warnings and the self-check passed (success and failure paths).

Not included: editing, toggling or deleting todos, cancellation handling (a cancelled load ends in `.failed`), and a SwiftUI view.
