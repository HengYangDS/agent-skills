# Local markdown tracker conventions

This repo has no issue tracker, so wayfinder state lives here as markdown files.

- `map.md` is the map issue (label `wayfinder:map`). Its children are the files in `tickets/`.
- Each ticket file's frontmatter carries `id`, `title`, `labels` (`wayfinder:<type>`, one of `research`, `prototype`, `grilling`, `task`), `state` (`open` or `closed`), `assignee` (a dev name; empty means unclaimed) and `blocked_by` (list of ticket ids; this is the blocking convention, since there is no tracker with native blocking).
- Claim a ticket by setting `assignee` before any work.
- The **frontier** is the tickets where `state: open`, `assignee` is empty and every id in `blocked_by` is `closed`.
- Resolve a ticket by writing the answer under `## Resolution`, setting `state: closed`, and adding one line to the map's `Decisions so far` naming the ticket and its gist.
- Assets made while resolving a ticket are linked from the ticket, never pasted in.
