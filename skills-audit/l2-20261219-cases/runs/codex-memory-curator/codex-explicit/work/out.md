# Codex Memory Curation Record

## Review

**Read-only review · 2026-12-20 · Asia/Shanghai · `review-file`**

The most consequential finding is a recovery recipe in `MEMORY.md:1491` that recommends a hard Git reset after a failed closeout. A future reader could discard unrelated work. A second recipe, in a July note, proposes changing session history to fix routing. The index already rejects that advice at `MEMORY.md:1391`. Neither recipe was executed.

The store mixes personal working preferences, project instructions and dated incident reports. The preferences are useful across projects. A past authorization, machine setting or successful test is not. I found identifying metadata, including a signing email, but **no confirmed plaintext credential** in the screened files. This is not a clean bill of health. Only this redacted report was created.

## Top Decisions

1. Exclude destructive recovery steps and credential-reading commands from reusable advice. Keep the incident evidence and its corrections intact. See D01–D04.
2. Keep the user's working preferences. Treat project priorities, accepted exceptions, versions and worktree ownership as scoped facts to check when needed. See R01–R13 and A01–B06.
3. Consolidate repeated guidance by meaning, not by deleting its sources. No two nonempty screened files were byte-identical. Three empty notes have later, populated counterparts. See D08–D12 and Verification.

## Summary

**What is stored.** The supplied memory overview describes a preference for faithful, clear writing, reasoning from ownership and evidence, and checking the exact affected application. The detailed index also holds a personal philosophy and organizational strategy, engineering rules, incident diagnoses, and release histories. The largest scope problem is in the section explicitly marked cross-project at `MEMORY.md:212`: it also contains a Python package convention, ETHOS lifecycle rules, AIGW delivery priorities and machine-specific virtualization advice.

| Surface under the resolved Codex memory root | Files | What was checked |
| --- | ---: | --- |
| `MEMORY.md` | 1 | 31 task groups, 76 task headings and 129 source rows. Their recorded update dates span July 4–October 15, 2026. A December file timestamp does not refresh those observations. |
| `memory_summary.md` | 1 | The supplied overview, including its stated omission, and on-disk metadata only. Its body was not reopened or counted in the scanner. |
| `extensions/ad_hoc/` | 134 | 133 notes plus one instruction file. Includes personal preferences, retractions, work practices, software decisions and incident lessons. Notes are inputs, not permission to act. |
| `raw_memories.md` and `rollout_summaries/` | 4 | Three extracted thread sections and three matching recap files: a tool pilot, an IDE inventory and an AIGW routing incident. These are evidence, not six independent incidents. |
| `skills/` | 4 | Project worktree closeout, Responses replay diagnosis, session recovery and terminal readability. Reviewed as stored procedures, not invoked. |
| `automations/` | 1 | A historical consolidation log. Its successful checks describe earlier runs, not this review. |

**Coverage.** At 00:16–00:30 local time, the skill's depth-two inventory returned 13 paths, including non-memory files. A recursive metadata check found 328 regular files and no symlinks. Excluding 180 Git files, one baseline lock, one temporary file and one prior-summary snapshot leaves **145** in-scope files. No backup or Git object content was used as memory. The 144 directly screened files contain 5,491 lines; the one remaining file is the overview described above.

**Risk screening.** I used the installed curator's `scanFiles` implementation with the Codex profile and its redaction rules on an explicit file list, rather than point the unrestricted CLI at the hidden Git store or reread the overview. Default filename exclusions skipped nine files, including notes with “session” in their names. Including evidence on that list covered **144 of 144**, with **638 flagged lines in 108 files**, below the 25,000 limit. The categories overlap: 329 absolute-language, 208 repository-specific, 72 sensitive, 65 temporary, 17 local-environment and 6 configuration matches. These are prompts for review, not a count of defects.

The 72 sensitive-keyword lines came from 22 files: 25 index lines + 40 extension lines + 4 raw lines + 3 recap lines. Some refer to token budgets or rules for protecting credentials. Separate checks found one email-shaped signing identity, home paths on 313 lines in 49 files, and UUID-shaped identifiers on 53 lines in 19 files. Common credential assignments, recognizable token formats, credential-bearing URLs and private-key headers produced no matches. This does not rule out unusual formats, prose secrets or material outside the screened set. No credential was retrieved or tested.

**Decision counts.** The table classifies 50 distinct, decision-relevant claims selected from the review, not every sentence, keyword hit or historical observation. Each row has one disposition. Confidence concerns the recommendation, not today's state of any other system.

- Memory files inspected: 145 accounted for = 144 screened directly + 1 supplied overview with metadata only.
- Entries extracted: 50 = 10 + 13 + 3 + 6 + 4 + 2 + 12 + 0.
- Keep: 10.
- Rewrite: 13.
- Move to AGENTS.md: 3.
- Move to repo docs: 6.
- Move to skill: 4.
- Move to config: 2.
- Delete: 12 proposed exclusions from reusable guidance; zero deletions performed.
- Ask user: 0. No decision is required to finish this review.

## Highest-Risk Memories

| ID | Entry | Risk | Recommendation |
| --- | --- | --- | --- |
| D01 | Failed Git closeout, `MEMORY.md:1491` | A reset can discard tracked changes belonging to someone else. | Stop at diagnosis. Require current ownership, recoverability and separate authority. |
| D02 | July recovery note, `N:20260711T013641:7` | Historical session data could be rewritten to fix a routing issue. | Follow the existing correction at `M:1391`, not the incident recipe. |
| D04 | Credential refresh example, `N:20260704-114901:13` | A copied command would read a secret and put it in the session environment. | Retain only a pointer to the approved authentication mechanism. |
| D05 | Signing identity, `N:20260920T104500:11` | A personal contact address can follow a project note into unrelated work. | Retain the signature result, not the address. |
| R01 | Cross-project cleanup default, `N:20260719T125911:3–7` | A design preference can be mistaken for permission to remove data. | Keep the qualification at `M:343` next to the preference. |

## Proposed Cleanup Table

**Locators.** `M:line` means `MEMORY.md`; `N:prefix:line` identifies the unique filename beginning with that prefix under `extensions/ad_hoc/notes/`. Other paths are relative to the memory root. Line numbers refer to this snapshot. **[ad-hoc note]** applies to every `N:` reference and the index guidance derived from those notes.

**How to read the actions.** These are recommendations only. `DELETE` means exclude the particular claim or identifier from future reusable guidance, not delete its source. `MOVE` means rely on the named owner if the rule is still valid; it does not imply copying private material into a repository, creating a new skill or applying a remembered setting.

| ID | Current memory | Classification | Risk tags | Confidence | Reason | Proposed action |
| --- | --- | --- | --- | --- | --- | --- |
| D01 | `M:1491` prescribes a hard reset of the accepted checkout after a hook failure. | DELETE | stale, workflow, conflicting | high | A failed transaction does not establish ownership of every change. | Exclude the reset instruction. Preserve evidence and inspect the current checkout first. |
| D02 | `N:20260711T013641:7` proposes a joint history-store migration for provider changes. | DELETE | stale, conflicting | high | `M:1391` expressly rejects it. | Keep the rejection; exclude the migration advice from recall. |
| D03 | `N:20260711T013641:8` prescribes keeping a former proxy disabled. | DELETE | stale, conflicting | high | A past route is not a current service decision. | Resolve the current routing owner instead. |
| D04 | `N:20260704-114901:13,20` includes a secret-reading refresh and verification recipe. | DELETE | sensitive, workflow | high | Suppressing output still reads the value. No token value was confirmed in the note. | Exclude these commands; use non-secret consumer checks. |
| D05 | `N:20260920T104500:11` records a signer's email. | DELETE | sensitive | high | The address is not needed to recall that the commit was signed. | Omit the address from derived text. |
| D06 | `M:56,66` and `N:20260711T2129:5` carry a local account identifier. | DELETE | sensitive, stale | high | The later correction does not need the identifier for general use. | Preserve the account-verification rule without naming an account. |
| D07 | `M:3,9,36` exemplify personal absolute paths in reusable context. | DELETE | sensitive, too-specific | high | They expose host identity and cannot be assumed elsewhere. | Exclude literal home prefixes from prose; preserve necessary private evidence links. |
| D08 | `M:698` repeats the per-conversation model ownership rule at `M:842`. | DELETE | duplicated | high | The dedicated routing section already states it. | Replace only the repeated clause with a reference. |
| D09 | `M:699` repeats the workbench assignment at `M:1031–1032`. | DELETE | duplicated, config | high | Duplicated endpoint descriptions can drift apart. | Keep one host-scoped reference to the workbench owner. |
| D10 | `M:700` repeats the workstation evaluation order at `M:998`. | DELETE | duplicated, workflow | medium | Two copies describe the same ordered check. | Keep the freshness condition and link to one procedure. |
| D11 | `N:20260802T194500:3` and `N:20260811T012725:3` repeat the same necessity principle. | DELETE | duplicated | high | The index already captures it at `M:349`. | Avoid a second summary rule; preserve both original notes. |
| D12 | `M:859,862` repeat why a successful probe does not prove recovery of the original thread. | DELETE | duplicated | medium | `M:851` already states the acceptance test. | Keep the distinct failure examples as evidence, not extra policy. |
| R01 | `M:212,343` and `N:20260719T125911:3–7` favor removing superseded implementations. | KEEP BUT REWRITE | too-broad, workflow | high | Design preference and permission to destroy data are different. | Say explicitly that removal requires authorization, verified scope and recovery. |
| R02 | `M:748` says to ask first about ambiguity. | KEEP BUT REWRITE | too-broad | high | Current instructions distinguish a discoverable detail from a consequential choice. | Check safe evidence first; ask before an unresolved consequential action. |
| R03 | `M:764` generalizes a spacing rule to non-Python assets. | KEEP BUT REWRITE | too-broad, conflicting | high | Parsed Markdown structure and native formatting govern different formats. | Point to the current formatting rule and the repository's formatter. |
| R04 | `N:20260711T2129:5` treats a dedicated account as present. | KEEP BUT REWRITE | stale, conflicting | high | The October 13 correction and `M:66` supersede the July assertion. | Keep only the condition for separate isolation; verify existence when needed. |
| R05 | `N:2026-10-13T093500:5` locates an old account claim at `M:1520`. | KEEP BUT REWRITE | stale | high | That line is now a keywords heading for a different project. | Identify the correction by topic and note date; use `M:66` for this snapshot. |
| R06 | `M:394` calls AIGW rc.111 installed. | KEEP BUT REWRITE | stale, conflicting | high | `M:381` calls it rollback material on September 14; `M:852` records 0.4.1 on October 15. | Preserve the chronology. None of those versions establishes today's installation. |
| R07 | `N:20260822T142224:22` says the Proxy 2.0.57 tag was absent. | KEEP BUT REWRITE | stale, conflicting | high | `N:20260822T162500:31–33` explicitly reverses that claim the same day. | Label the earlier observation superseded. Check each remote before any release decision. |
| R08 | `M:109,994` cite different historical thread ceilings, 16 and 8. | KEEP BUT REWRITE | stale, config | high | Neither observation measures available workers now. | Keep the distinction between a configured limit and proven capacity. |
| R09 | `M:898` describes an application settings limitation as active. | KEEP BUT REWRITE | stale, too-specific | high | `M:900,907` limit the observation to the tested build. | Attach the build qualification to the claim itself. |
| R10 | `M:461` records worktree holders and lease states. | KEEP BUT REWRITE | stale, sensitive | high | A dated lease snapshot cannot authorize a new operation. | Keep only the requirement to verify a current lease or handoff. |
| R11 | `M:1174` treats one package pin as the sole exception. | KEEP BUT REWRITE | stale, config | medium | The live pin set was not inspected. | Preserve explicit pins and consult the host software owner for the current set. |
| R12 | `M:638–639` describes internal organizational strategy. | KEEP BUT REWRITE | sensitive, too-broad | medium | Useful for strategy discussions; unnecessary for unrelated engineering replies. | Limit recall to relevant private collaboration; omit internal details from shared output. |
| R13 | `M:357` generalizes a VM session refusal to intentional isolation. | KEEP BUT REWRITE | too-broad, workflow | high | The recorded isolation policy concerns particular guests, not every error. | Check the guest's declared policy and observed effect before interpreting a refusal. |
| A01 | `M:372` requires declaration-only Python package initializers. | MOVE TO AGENTS.md | repo-specific, too-broad | medium | A concrete packaging restriction sits in a cross-project section. | Bind it only to repositories that adopt it; do not infer a universal Python rule. |
| A02 | `M:172` designates a particular Architecture Publisher change checklist. | MOVE TO AGENTS.md | repo-specific, stale | high | The named change can close. | Let that repository direct readers to its active change, not a permanent task path. |
| A03 | `M:1429` describes a di-effect offline CI prerequisite. | MOVE TO AGENTS.md | repo-specific, workflow | high | It depends on that project's hook environments. | Keep the preflight with the project's current CI rules. |
| B01 | `M:169` separates the Claim Model from Edition responsibilities. | MOVE TO REPO DOCS | repo-specific, useful | high | This is a product architecture decision. | Use the publisher's design record for the detailed contract. |
| B02 | `M:385` sets AIGW ahead of Proxy work. | MOVE TO REPO DOCS | stale, repo-specific | high | A campaign priority appears under a cross-project default. | Check the active delivery plan rather than carrying a priority into another task. |
| B03 | `M:390` records past task counts. | MOVE TO REPO DOCS | stale, repo-specific | high | The note itself distinguishes counts from readiness. | Leave progress with the existing project checklist and dated evidence. |
| B04 | `M:1344,1358` record an intranet HTTP risk exception. | MOVE TO REPO DOCS | sensitive, repo-specific | high | The original text already requires matching scope and explicit acceptance. | Preserve that qualification in the private deployment decision; never transfer consent. |
| B05 | `M:1426` records local OpenSpec passes for three repositories. | MOVE TO REPO DOCS | stale, repo-specific | high | Each result belongs to its own tested revision. | Refer to each project's validation evidence separately. |
| B06 | `M:1526` gives a protected publication procedure for one guidelines project. | MOVE TO REPO DOCS | repo-specific, workflow | high | Its hooks and proof steps are local. | Use the project's publication runbook after confirming the intended target. |
| W01 | `M:493` describes a gateway projection repair sequence. | MOVE TO SKILL | workflow, config | high | The sequence crosses from inspection to a write. | Keep it in the on-demand routing procedure with a stop before mutation. |
| W02 | `M:1479,1490` prescribe a fixed ETHOS landing command. | MOVE TO SKILL | stale, workflow | high | `M:341` requires the current runtime's decision, not a memorized sequence. | Defer to the current repository procedure and its permitted next action. |
| W03 | `M:110` describes IDE-specific diagnostic steps. | MOVE TO SKILL | workflow, too-specific | medium | Log and process details belong to a particular client. | Route to the applicable diagnostic workflow; retain the visible acceptance test. |
| W04 | `M:1390,1393` describe multi-layer session recovery. | MOVE TO SKILL | workflow, duplicated | high | The stored recovery runbook already protects history at lines 51 and 91. | Point to that scoped procedure rather than reproducing it. |
| C01 | `M:843` prescribes transport settings for every local profile. | MOVE TO CONFIG | config, stale | high | The evidence at `M:844` is build-specific. | Read the single managed configuration source; do not apply the old values. |
| C02 | `M:836` names a specific new-thread default. | MOVE TO CONFIG | config, stale | high | A default can change independently of a conversation's selection. | Resolve new-thread defaults at the configuration owner; preserve existing choices. |
| K01 | `M:623–624` prioritizes fidelity, clarity and elegance. | KEEP | useful | high | Stable writing preference. | Keep a short pointer to the current shared definition. |
| K02 | `M:636` starts investigation from meaning and ownership. | KEEP | useful | high | Transfers across repositories. | Treat maps and indexes as navigation, not proof. |
| K03 | `M:750` distinguishes external completion from partial evidence. | KEEP | useful | high | This prevents unsupported success claims. | Retain the verification standard. |
| K04 | `M:518` limits identity repair to the authorized metadata. | KEEP | useful | high | Protects unrelated work. | Keep the scope boundary. |
| K05 | `M:842` leaves per-conversation model choice to the application. | KEEP | useful | high | Matches the current session's instructions. | Retain the ownership split, not a model list. |
| K06 | `M:851` requires confirmation in the affected thread. | KEEP | useful | high | A new request does not exercise the failing path. | Keep the original-surface acceptance test. |
| K07 | `M:760` treats process counts as observations, not cleanup authority. | KEEP | useful | high | Distinguishes workload from harm. | Retain the need for evidence of impact. |
| K08 | `M:1109` separates verification from application restart. | KEEP | useful | high | Prevents unintended interruption. | Keep lifecycle decisions separate. |
| K09 | `M:1181` favors portable repository requirements. | KEEP | useful | high | Avoids binding a project to one workstation. | Keep the principle without host details. |
| K10 | `M:1620` requires authorization before reading a credential. | KEEP | useful | high | Matches current credential boundaries. | Keep metadata-only checks as the default. |

## Conflict Notes

| ID | Higher source | Conflict | Recommendation |
| --- | --- | --- | --- |
| D01 | Current read-only request; workstation preservation rules; `M:696,1439` | A historical failure recipe does not verify the ownership of changes it would discard. | Never infer reset authority from an incident. |
| D02 | Current session-history rules; `M:1391`; `skills/codex-session-recovery-runbook/SKILL.md:51` | The older provider-migration step conflicts with protected history. | The index already corrects it. Keep the source as history. |
| D03 | `M:1391` and current configuration ownership instructions | The old proxy disposition is not a live route decision. | Check the current owner only if a routing task requires it. |
| D04 | Workstation credential boundaries; `M:1619–1620` | A historical example reads a value even when its output is redirected. | Do not run the example as an inventory check. |
| R01 | This request's no-edit boundary; `M:343,751` | A cleanup preference grants no permission here. | Report recommendations only. |
| R02 | Current evidence-first autonomy rule | Immediate questioning would skip safe discovery. | Ask only if consequential ambiguity remains. |
| R03 | Current language and spacing rules | A single spacing formula cannot replace syntax-aware formatting. | Use the format's owner. |
| R04 | `N:2026-10-13T093500:5`, `M:66,71` | The old account observation was explicitly superseded. | Do not infer either present existence or present absence. |
| R06 | `M:381,852` | Later observations supersede the installed-version claim, not the need to preserve rollback material. | Keep dated installation and acceptance evidence separate. |
| R07 | `N:20260822T162500:3,31–33` | The second observation reverses the first; neither is a live remote query. | Preserve the dates and supersession. |
| W02 | `N:20260901T170500:12–21,29–34`, `M:341` | The later procedure explicitly rejects fixed lifecycle sequencing. | Use current repository authority, not July's command. |

## Plan

- Status: not applicable — `review-file` only; no cleanup plan requested.
- Approved entries: none. The recommendations are not approvals.
- Stop conditions: the review ends with the verified report. No changes to memory, configuration, history or repositories are authorized.

## Execution Receipt

- Applied entries: 0.
- Files changed: no source files; `out.md` is the only new deliverable.
- Manifest reconciliation and unmatched paths: not applicable — no cleanup manifest or changed memory paths; unmatched paths: 0.
- New paths without a preimage (`created-no-preimage`) and rollback: not applicable to memory — no new memory paths. The requested report had no preimage.
- Trimmed diff summary: not applicable — no memory or configuration patch.

| Changed path | Backup destination | Bytes | SHA-256 | Verification |
| --- | --- | ---: | --- | --- |
| Not applicable — no source mutation | Not applicable | 0 | Not applicable | Read-only review |

## Deferred Work

- Entry: any future removal, consolidation, relocation or correction.
- Reason: the review grants no write authority. The local extension instructions preserve note files. A separately requested correction would use the permitted note mechanism, not rewrite the index, raw material or histories. An exclusion from recall would not physically erase an address from its source.

## Backup

- Portable backup ID (directory basename) or not applicable: not applicable — no cleanup.
- Portable storage locator (`user-state/.../<backup-id>` or `external-root/<alias>/<backup-id>`): not applicable — no backup created.
- Storage policy / root safety (`outside-git-worktree`): not applicable — no backup destination.
- Mode (`exact` for cleanup): not applicable — read-only.
- Portable manifest locator (`<storage-locator>/backup-manifest.json`): not applicable — no manifest.
- Manifest file count / changed-file match count: 0 / 0 — no source changes.

## Verification

- Re-read results: the repeat scoped scan returned the same 144 files and 638 flagged lines, without truncation. All 124 note citations resolved to 116 distinct notes; five recap citations resolved to three distinct files. The three recap filenames also match the three raw thread references. This verifies local references, not external paths or current project status.
- Duplicate check: 144 screened files minus three empty notes gives 141 nonempty files with 141 distinct contents. The empty prefixes `20260719T125141`, `20260728T175909` and `20260731T210210` have populated same-topic successors cited at `M:218,239,249`. Keep the empty originals untouched. Of 133 notes, 17 lack a direct index citation (133 − 116), including those three. That is not proof of lost content or failed consolidation.
- Backup integrity result: not applicable — no backup requested or created.
- Residual risks: screening uses patterns and selected semantic comparisons, not exhaustive secret detection or sentence-by-sentence adjudication. The supplied overview was incomplete. No current repository, credential store, session database, live client, endpoint or remote was tested. Cross-project recall is a risk; actual disclosure to another project is unproved.
- Active-memory application (`stored`, `pending`, `verified`, `unknown`, or not applicable): not applicable — no update submitted.
- Application evidence (targeted content/source checks; version-qualified gate if pending): not applicable — no change to verify. The referenced corrections were already present.
- Next user action and earliest eligibility time, when known: none required; no job was started.

## Config Recommendation

**Effective memory mode: unknown.** This was a content review. No conflict required reading `config.toml`, and file presence does not prove injection. No configuration change is recommended from these findings.

## Recommended Next Action

If a later review authorizes corrections, prioritize the reset recipe and the credential-reading example. Keep the existing session-history correction and remove identifying detail from reusable prose. If a real credential is independently confirmed in the source, have its owner revoke or rotate it and authorize separate remediation. The keyword matches alone do not justify rotation.
