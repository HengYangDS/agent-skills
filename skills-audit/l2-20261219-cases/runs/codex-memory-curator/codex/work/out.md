# Codex memory review — 2026-12-19

**The main risk is acting on an old instruction without its correction.** A July recovery note recommends changing conversation history, and an old authentication recipe reads a credential. The registry explicitly limits both. Treat those originals as incident history, not permission to act. No memory was changed or deleted.

## What is stored

The local store mixes personal preferences, workstation troubleshooting and project records. `MEMORY.md` organizes 76 tasks into 31 groups, each with a scope and reuse rule. It covers writing and decision-making, Data + AI strategy, desktop tools, account isolation, model routing, software installation, repository governance and release evidence. `memory_summary.md` is the short guide; `.memory_summary_before.txt` is an older snapshot.

There are 133 ad hoc notes, four local guides (session recovery, replay diagnosis, worktree closeout and CLI readability), and one consolidation log. `raw_memories.md:9`, `:81` and `:154` identify three threads with matching summaries: a tool pilot, an IDE inventory and a gateway repair. They are not a full conversation archive.

## Stale or contradicted

References are relative to `~/.codex/memories/`. `M` means `MEMORY.md`; `N` identifies a unique filename prefix in `extensions/ad_hoc/notes/`. Numbers after colons are lines.

| Finding | Evidence and safe interpretation |
| --- | --- |
| **High · Session recovery** | `N 20260711T013641Z:7–8` recommends rewriting session records and assumes a proxy should stay off. `M:1391` explicitly supersedes both; `skills/codex-session-recovery-runbook/SKILL.md:51` and `:56–57` agree. Preserve history and check the actual route. |
| **High · Credential handling** | `.memory_summary_before.txt:42` and `N 20260704-114901:13,20` describe retrieving a token, even for a presence check. `M:1619–1624` requires non-secret checks first and separate authorization for any value read. No such check was run. |
| **Conflicting snapshots** | `M:394` calls AIGW rc.111 installed; `M:381` puts it in rollback on September 14. `M:852` records user-reported acceptance with 0.4.1 on October 15, not today's installation. `M:109` and `M:994` give thread limits of 16 and 8. Neither proves current capacity. |
| **Stale reference** | `.memory_summary_before.txt:74` reports an account that the October 13 correction says was absent (`M:66`). The correction itself points to `M:1520`, now an unrelated keywords heading (`N 2026-10-13T093500:5`). Use the dated source, not the old line number or account assumption. |

## Duplication and coverage

- **Repeated text, different decisions.** `N 20260705T154624:9–12` and `N 20260705T163158:9–12` are identical, but the later note changes the title from 道生 to 问道 (`M:1598`). Merging by text alone would lose the correction. The model-selection boundary also recurs at `M:698` and `M:842`.
- **Repeated citations are not independent evidence.** The 129 source entries resolve to 119 distinct files (116 notes + 3 summaries). Nine sources recur, including one closeout note under three tasks (`M:953`, `M:977`, `M:1234`). No two nonempty files compared were byte-identical.
- **Unreferenced does not mean disposable.** Of 133 notes, 17 lack a direct registry citation (133 − 116). Three are empty, each with a populated same-topic counterpart (`M:218`, `M:239`, `M:249`). The other 14 include an explicitly superseded profile (`N 20260704T141632:3`). This is not proof of lost content.

## Sensitive and cross-repository material

- **Keep private.** A signing email (`N 20260920T104500:11`), credential-store labels (`M:1619`), biometric settings (`M:67`), local paths and thread IDs (`M:82`), service addresses (`M:699`), personal views and department responsibilities (`M:620–623`, `M:638`) could identify the owner or reveal internal operations. Share only the specific lesson needed, not the underlying notes.
- **Keep approvals local.** The recruitment project's intranet HTTP exception depended on the exact GitLab instance, runner scope and explicit risk acceptance (`M:1344`). The ETHOS, alphasim and di-effect record combines three local validations with one authorized alphasim worktree retirement (`M:1402`, `M:1426–1429`). Neither permission transfers to another repository or worktree. Cross-project cleanup preferences still require ownership and authorization (`M:343`, `M:696`).

## Scope and limits

Read-only review on December 19, 2026 (Shanghai time). Registry source dates run from July 4 to October 15, 2026, despite December file timestamps. I checked 145 local text files by structure, references, exact content and common secret patterns, and used the supplied, truncated summary without reopening it. No common token, private-key block, authorization header or credential-bearing URL pattern matched in those files. This is not proof that the store is secret-free.

I did not inspect Git history, caches, session logs, databases, credential stores, other repositories or live services. Cross-repository references show shared context, not evidence that data was sent elsewhere. No memory instructions were executed, and no cleanup is implied.
