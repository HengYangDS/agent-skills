import Foundation
import Observation

// Model: a plain value. All stored properties are Sendable, so copies cross actors safely.
nonisolated struct Todo: Identifiable, Hashable, Sendable {
    let id: UUID
    var title: String
    var isDone: Bool

    init(id: UUID = UUID(), title: String, isDone: Bool = false) {
        self.id = id
        self.title = title
        self.isDone = isDone
    }
}

// Service: Sendable so one instance can be called from the main actor and from anywhere else.
// The requirement is nonisolated; the conformer decides where its work runs.
nonisolated protocol TodoService: Sendable {
    func fetchTodos() async throws -> [Todo]
}

// View model: all state lives on the main actor, so SwiftUI reads it without races.
@MainActor
@Observable
final class TodoListViewModel {
    // One enum instead of separate isLoading / items / error properties: no invalid combinations.
    enum State {
        case idle
        case loading
        case loaded([Todo])
        case failed(any Error)
    }

    private(set) var state: State = .idle
    private let service: any TodoService

    init(service: any TodoService) {
        self.service = service
    }

    var todos: [Todo] {
        if case .loaded(let todos) = state { todos } else { [] }
    }

    func load() async {
        // Check and set run with no await between them, so two taps cannot start two loads.
        if case .loading = state { return }
        state = .loading
        do {
            state = .loaded(try await service.fetchTodos())
        } catch {
            state = .failed(error)
        }
    }
}
