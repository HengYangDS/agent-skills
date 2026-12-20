import Foundation
import Observation

struct TodoItem: Identifiable, Equatable, Sendable {
  let id: UUID
  let title: String
  let isCompleted: Bool
}

protocol TodoService: Sendable {
  func fetchTodos() async throws -> [TodoItem]
}

@MainActor
@Observable
final class TodoListViewModel {
  enum LoadState {
    case idle
    case loading
    case loaded
    case failed(any Error)
  }

  private let service: any TodoService
  private(set) var items: [TodoItem] = []
  private(set) var loadState: LoadState = .idle

  init(service: any TodoService) {
    self.service = service
  }

  func load() async {
    guard !Task.isCancelled else { return }
    if case .loading = loadState { return }

    let previousState = loadState
    loadState = .loading
    do {
      let fetched = try await service.fetchTodos()
      try Task.checkCancellation()
      items = fetched
      loadState = .loaded
    } catch {
      loadState = Task.isCancelled || error is CancellationError ? previousState : .failed(error)
    }
  }
}
