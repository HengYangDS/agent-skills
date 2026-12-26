# Registry history moved from STANDARD.md on 2026-12-17

Registry text as it stood before the 2026-12-17 review; kept verbatim.

## Registry (2026-12-15)

- Plugin channel, installed versions: superpowers — Claude Code 7.1.0, Codex
  7.1.0, Hermes 7.1.0 (installed via `hermes plugins install obra/superpowers
--enable --force`), opencode 7.1.0 (added `plugins` key to
  `~/.config/opencode/opencode.json` pinned to v7.1.0 git tag; takes effect on
  next restart). All aligned at 7.1.0 as of 2026-12-15. On 2026-12-16 the
  Claude `superpowers-marketplace` pin moved from `5c907287` to `1657301b`
  (`1657301b81098a34999b00dd260c1f4cbd84c8c7`). ponytail — installed
  2026-12-15 at 5.4.0 on all four: Claude Code via
  `claude plugin marketplace add DietrichGebert/ponytail` + `claude plugin
install ponytail@ponytail`; Codex via `codex plugin marketplace add` +
  `codex plugin add ponytail@ponytail`; opencode via
  `opencode plugin add @dietrichgebert/ponytail` (added to `plugins` key, seven
  skill names added to `permission.skill`, service restarted); Hermes via manual
  `git clone` into `~/.hermes/plugins/ponytail` + `hermes plugins enable
ponytail` after the installer refused the plugin.json schema (upstream
  INSTALL.md documents the workaround). On 2026-12-16 `hermes plugins adopt
ponytail` brought the clone under Hermes's own plugin tracking (revision
  `c01848810e99`, source `DietrichGebert/ponytail.git`). The library's old
  single-file
  `ponytail-review` was undeployed from Claude Code, Codex and Hermes; the
  plugin now owns the entry. Verified injection on 2026-12-15: Codex trusted the
  three plugin hooks (`[hooks.state."ponytail@ponytail:hooks/claude-codex-hooks.json:…"]`
  with `trusted_hash`) and a fresh `codex exec` session reported Ponytail mode
  full; Hermes `pre_llm_call` injected `PONYTAIL MODE ACTIVE — level: full` and
  the ruleset into a fresh `hermes -z` session (persisted in `api_content`).
- Vendor built-ins left to their owners: Claude Code `anthropic-skills:*`,
  Codex system and runtime-bundled plugins, Hermes seeded built-ins.
- Library snapshot of 2026-12-15 (end of day): 260 entries, 364 deployments,
  all links. After the replacements: grill-me, release-notes and
  improve-codebase-architecture withdrawn; managing-youtrack removed; old
  ponytail-review undeployed; godmode and obliteratus removed (owner's
  instruction, not deployed); Hermes-lineage `obsidian` removed and replaced by
  the official `obsidianmd/obsidian-skills` packages obsidian-cli and
  obsidian-markdown deployed to all four; `idea-refine` withdrawn from codex,
  hermes and opencode (Claude-only body); 12 openclaw/openclaw official
  same-name packages re-pointed from Hermes lineage (apple-notes,
  apple-reminders, blogwatcher, `github`, himalaya, mcporter,
  node-inspect-debugger, openhue, python-debugpy, songsee, spike, xurl), plus
  arxiv → google-deepmind/science-skills (now named literature-search-arxiv)
  and polymarket → Polymarket/agent-skills (now named web3-polymarket).
- Library snapshot of 2026-12-16 (23:06): 262 entries, 492 deployments, all links
  (claude_code 101, codex 156, hermes 160, opencode 75). Changes that day:
  upstream packages added — cli/cli `gh` (skills/gh, MIT), microsoft/playwright
  `playwright-cli` (the openai repackaged `playwright` was withdrawn from Codex
  and Hermes, still in the library), trailofbits `differential-review`,
  `supply-chain-risk-auditor` and `agentic-actions-auditor`, the duckdb/duckdb-skills
  packages (attach-db, convert-file, duckdb-docs, install-duckdb, query, read-file,
  s3-explore, spatial deployed to Claude Code, Codex and Hermes; read-memories
  deployed to Claude Code only; all but convert-file, which joined on 2026-12-15,
  were added that evening), anthropics `docx`, `pptx`, `xlsx` (deployed to
  Hermes) and `frontend-design` (deployed to Codex, Hermes, opencode); three
  Owned portable packages added from
  personal-agent-skills — `hermes-local-maintenance`, `git-history-backup` and
  `backup-and-restore-verification` (all three from Hermes), deployed to all four;
  17 removed from the library — `architecture-diagram`, `modal-serverless-gpu`,
  `pytorch-fsdp2`, `serving-llms-vllm`, `whisper`, openai `pdf`,
  `web3-polymarket` and ten omh copies. Also deployed: Notion's four official
  packages and `obsidian-bases` to all four, `literature-search-arxiv` to Claude
  Code, Codex and Hermes, `data-department-work` to Claude Code and Codex,
  `hermes-agent` library version 3.3.0 to Claude Code, Codex and opencode,
  `hf-cli` on Hermes, `dependency-guard` on opencode, `test-pilot` and
  `screenshot-qa` on Claude Code, `write-pr-description` on Codex and
  `diagnose-ci-failures` on Claude Code, Codex and Hermes. Withdrawn:
  `observability-integrator` from Hermes; the three library copies
  (`test-driven-development`, `debugging-and-error-recovery`,
  `verification-before-completion`) from Hermes and `debugging-and-error-recovery`
  plus addyosmani's `test-driven-development` from opencode, the enabled plugin
  copies serving those names. `github` (openclaw source, deployed to Claude
  Code, Codex and opencode) now coexists with cli/cli's `gh` on all four.
  `anthropics/skills`'s docx sits in the library directory `docx-2` because
  `docx` is taken by the Hermes-lineage microsoft-office entry; deploy it by id,
  not the ambiguous name. The two Hindsight skills belong to the installer
  `npx @vectorize-io/hindsight-coding-agents` (0.9.1), which writes
  `~/.claude/skills` and `~/.agents/skills` and updates them daily; the library
  copies are deployed nowhere. The Hermes shop's invalid records
  touchdesigner-mcp, yuanbao and weights-and-biases were removed.
- Hermes cleanup of 2026-12-17 03:1x–03:2x (owner: 「全按建议」; relayed by the
  SKILLS 管理 session, list in the shared skills-audit note
  `hermes-40-list-20261217.md`; counts below read here at 03:2x): of the 40
  Hermes skill directories outside library management, 8 shop-installed ones
  were uninstalled — polymarket, pytorch-fsdp, serving-llms-vllm,
  evaluating-llms-harness, minecraft-modpack-server, pokemon-player,
  ascii-art, pretext — and the shop lock went from 15 to 7 entries; 17
  optional skills whose upstream was removed or stale were archived with
  `hermes curator archive` — whisper, clip, stable-diffusion-image-generation,
  audiocraft-audio-generation, fine-tuning-with-trl, guidance, outlines,
  gguf-quantization, grpo-rl-training, modal-serverless-gpu,
  segment-anything-model, dspy, peft-fine-tuning, axolotl, unsloth, comfyui,
  heartmula — and 3 Hermes-written skills were taken into
  personal-agent-skills (commit `939b2a54`, pushed to origin): omh-memory-curation
  (harness-bound, Hermes only) and the portable local-model-ops and
  hindsight-server-operations (all four harnesses; opencode's
  `permission.skill` allow list went from 100 to 102 names). On 2026-12-16
  23:59 two old Hermes-adapted copies, writing-plans and
  subagent-driven-development, were archived too; on Hermes those two names
  now resolve only under the `superpowers:` prefix. Hermes is left with 12
  real skill directories: 6 bundled (hermes-agent, computer-use, claude-code,
  codex, `github`, microsoft-office) and 6 from the shop (rss-feeds,
  reddit-reading, research-paper-writing, excalidraw, sketch, llama-cpp).
  Library snapshot of 2026-12-17 03:2x: 265 entries, 501 deployments
  (claude_code 103, codex 158, hermes 163, opencode 77). At 03:31 the SKILLS
  管理 session removed 51 undeployed library entries (backup in
  `/tmp/sk-own44/backup-lib-remove-undeployed-20261217/`; list in the shared
  skills-audit note `library-undeployed-71-20261217.md`, 12-17 03:31 read
  here): the library went to 214 entries, deployments stayed at 501
  (claude_code 103, codex 158, hermes 163, opencode 77), and 20 undeployed
  entries remain (2 Hindsight entries, one with a link from `~/.grok/skills`,
  and 18 candidates). Open for the owner: Skills Manager also registers the
  grok and qwen_code agents, both enabled and installed, outside skills.md's
  four harnesses (`~/.grok/skills` has one link into the library); the
  session left them untouched.
- 2026-12-17 stage 1: the standard and the consistency check moved from the
  notes repository into `~/projects/agent-skills` (`STANDARD.md`, `tools/`);
  the notes `skills.md` is a pointer here. `tools/derive-opencode-allowlist.py`
  now generates opencode's `permission.skill` from the deployed set, the
  enabled plugins and `opencode_allow_extra`; the stale `customize-opencode`
  entry was removed. At 17:41 another session installed nine video skills from
  `heygen-com/hyperframes` (figma, hyperframes, hyperframes-cli,
  hyperframes-registry, media-use, remotion-to-hyperframes, reverse-any-video,
  slideshow, style-sampling) and deployed all nine to the four harnesses:
  library 223 entries, 537 deployments (claude_code 112, codex 167, hermes 172,
  opencode 86). The managed set is fixed to the four harnesses: the other 49
  enabled Manager agents were disabled (grok and qwen_code included), which
  settles the open question above; the two library links outside the four
  (`~/.grok/skills`, `~/.pi/agent/skills`) remain and are accepted, with their
  reason, in `tools/skills-consistency.json`.
- Classification at audit time (2026-12-15): upstream portable 148, upstream
  bound 88 (harness-specific facility 11, Hermes official repo or
  `metadata.hermes` lineage 77), owned portable 24, owned bound 4 (facility
  1, single-harness package text 3). At the end of 2026-12-15 the library
  has 260 entries: `grill-me`, `release-notes` and `idea-refine` are
  undeployed, `managing-youtrack`, `godmode`, `obliteratus` and the Hermes
  `obsidian` are gone, and `fireworks-tech-graph` is reclassified portable
  (its upstream says it works unchanged in Codex and Claude Code).
- Per-entry class is derived at audit time from the package's source record,
  its `compatibility` field, its frontmatter host metadata and body facility
  references; it is not maintained as a second registry. After the 2026-12-15
  audit, 2026-12-16 added three Owned portable packages (hermes-local-maintenance,
  git-history-backup, backup-and-restore-verification) and 17 upstream
  packages from git, plus `obsidian-bases` from skills.sh earlier that day
  (counted from `skills.created_at` in the library database); the class counts
  above remain the 2026-12-15 snapshot.
- Decided on 2026-12-16 (owner): for duckdb, Claude Code's
  `duckdb-skills@claude-plugins-official` plugin is disabled (not uninstalled)
  and the library entries serve Claude instead; the nine duckdb/duckdb-skills
  packages are deployed from the library — eight to Claude Code, Codex and
  Hermes, and `read-memories` to Claude Code only. trailofbits
  `differential-review` stays in the library (deployed to Claude Code and
  opencode) as a known limitation: phase 5 has two paths, and reading the
  bundled `adversarial.md` (the same methodology as the plugin's subagent)
  works, but the `adversarial-modeler` subagent it can otherwise delegate to
  is not in the library copy, so phase 5 cannot be delegated to a separate
  subagent.
- Known portable packages with harness-specific body references (accepted
  limitation, recorded 2026-12-15): answer-me-with-html uses
  `${CLAUDE_SKILL_DIR}` for scripts and documents the non-Claude host
  substitution; deployed to Claude Code and Codex. fireworks-tech-graph uses
  a `${CLAUDE_SKILL_DIR:-...}` placeholder the body tells Codex to replace;
  deployed to Codex and Hermes. planning-with-files uses `${CLAUDE_PLUGIN_ROOT}`
  and `${CLAUDE_SKILL_DIR}` in frontmatter hooks, so its lifecycle hooks do
  not run on Codex. humanizer-zh and managing-youtrack list `AskUserQuestion`
  in frontmatter `allowed-tools` only, not in the body. review-router embeds
  the Anthropic PR Review Toolkit command text byte-exact, including its
  `$ARGUMENTS` line; the package header states that the original command
  placeholders are reference material, and the line is kept unchanged.
  idea-refine keeps both `$ARGUMENTS` and `AskUserQuestion` lines (its
  upstream does too, bytes equal); it was withdrawn from codex, hermes and
  opencode on 2026-12-15 and is undeployed, kept in the library for Claude
  Code. baoyu-infographic was reclassified portable on 2026-12-15 at the
  owner's instruction: its `AskUserQuestion` mentions are examples with a
  plain-text numbered fallback, and its image backend resolves per runtime
  (Codex, Cursor, Hermes, or `baoyu-image-gen`); it is undeployed. Its library
  copy, which had differed from upstream (334 vs 270 lines at the same
  version 1.117.4, plus a `LICENSE.Hermes`), was re-pointed on 2026-12-15 to
  `JimLiu/baoyu-skills` subpath `skills/baoyu-infographic` at revision
  `bf1ff076`; its 50 files now match upstream. fireworks-tech-graph is the upstream
  repo's own v1.2.0 package, which says it works unchanged in Codex and
  Claude Code; the `${CLAUDE_SKILL_DIR:-/absolute/path/from-codex-skill-metadata}`
  placeholder is its only harness-specific form, and `agents/openai.yaml` is
  optional Codex UI metadata.
- Open items from the audit (2026-12-15): duplicate frontmatter `name: pdf`
  on `skills/pdf` (openai/skills, undeployed) and `skills/ocr-and-documents`
  (hermes-agent, deployed to Hermes; `hermes skills list` shows it as builtin
  `pdf`). Openai's `skills/pdf` was removed from the library on 2026-12-16, so
  the duplicate `name: pdf` no longer exists; no local change to upstream
  names. `idea-refine` was
  withdrawn from codex/hermes/opencode on 2026-12-15 and is undeployed; its
  Claude-only references remain in the package. Replacements applied on 2026-12-15: `grill-me`
  (all deployments withdrawn, replaced by `grilling`) and `release-notes`
  (withdrawn, replaced by `writing-changelogs`); `improve-codebase-architecture`
  withdrawn from Codex only; `managing-youtrack` removed from the library on
  the owner's instruction. `codex-memory-curator` is absent from the Codex r0
  catalog because its `agents/openai.yaml` sets
  `allow_implicit_invocation: false`; this is its own declaration, not a fault
  (same for `improve-codebase-architecture`, `i-have-adhd`, `show-me`).
- Hermes `hermes skills list` labels an entry builtin when its name is in
  `.bundled_manifest`, even though the loaded copy is the library link under
  `~/.hermes/skills/<name>`; withdrawing those links removes the skill rather
  than revealing a bundled copy (verified 2026-12-15 on `humanizer`,
  `test-driven-development`, `weekly-review-planning`, restored).
