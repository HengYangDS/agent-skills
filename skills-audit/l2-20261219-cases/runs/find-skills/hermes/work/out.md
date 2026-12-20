# Skill for database schema migrations — findings

Searched the open skills ecosystem on 2026-12-19 with `npx skills find "database migration"`
(and cross-checked on skills.sh). Several skills exist; the top candidate by installs is:

## Top candidate: `wshobson/agents@database-migration` (19.1K installs)

- Source repo: https://github.com/wshobson/agents (43,945 stars, last push 2026-12-14)
- Skill page: https://skills.sh/wshobson/agents/database-migration
- File: `plugins/framework-migration/skills/database-migration/SKILL.md` (333 lines)

What it covers:
- ORM migrations with Sequelize, TypeORM and Prisma (up/down examples, CLI commands)
- Schema transformations: adding columns with defaults, zero-downtime column renames, changing column types
- Data transformations (complex data migration example)
- Rollback strategies: transaction-based and checkpoint-based rollback
- Zero-downtime deployment and rollback planning

Install (global, non-interactive):

    npx skills add wshobson/agents@database-migration -g -y

Without the `@skill` suffix it installs the whole `wshobson/agents` package; always pin the skill name.

## Runner-up: `affaan-m/ecc@database-migrations` (15.9K installs)

More production-oriented and longer (502 lines): forward-only migrations, expand-contract
renames, concurrent index creation, batched backfills, and per-tool workflows for
PostgreSQL, Prisma, Drizzle, Kysely, Django and golang-migrate. Prefer this one if the
need is PostgreSQL/zero-downtime production safety rather than ORM basics.

    npx skills add affaan-m/ecc@database-migrations -g -y

Other, smaller matches: `bobmatnyc/claude-mpm-skills@database-migration` (453),
`aj-geddes/useful-ai-prompts@database-migration-management` (510),
`timescale/pg-aiguide@postgres-database-migration` (362).

## Notes

- Install counts are from the `npx skills find` output on 2026-12-19; nothing was installed.
- No database-specific migration skill was found that beats the two above on installs.
