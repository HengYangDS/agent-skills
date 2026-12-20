# Loading todos

Pass a `TodoService` to `TodoListViewModel(service:)` and call `await model.load()`.
The service and its `TodoItem` values are `Sendable`. The observable view model keeps
all changes to `items` and `loadState` on the main actor.

While a load is in progress, further calls return immediately. A failed refresh
keeps the last list and exposes the error in `.failed`. Cancellation restores the
previous state, even if the service returns items after cancellation.
