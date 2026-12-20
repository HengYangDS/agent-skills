import Foundation
import Observation

struct Todo: Identifiable, Hashable, Sendable {
    let id: UUID
    var title: String
    var isDone: Bool
}

protocol TodoService: Sendable {
    func loadTodos() async throws -> [Todo]
}

@MainActor
@Observable
final class TodoViewModel {
    private(set) var todos: [Todo] = []
    private(set) var isLoading = false
    private(set) var errorMessage: String?

    private let service: any TodoService

    init(service: any TodoService) {
        self.service = service
    }

    func load() async {
        isLoading = true
        defer { isLoading = false }
        do {
            todos = try await service.loadTodos()
            errorMessage = nil
        } catch {
            errorMessage = error.localizedDescription
        }
    }
}
