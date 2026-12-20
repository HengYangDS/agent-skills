# Database schema migration skills — findings

Search run: 2026-12-19, against the open skills ecosystem through `npx skills find` and skills.sh.

## Verdict

Yes — suitable skills exist. The top candidate is **`wshobson/agents@database-migration`**.
A close, deeper alternative is `affaan-m/ecc@database-migrations`.

## Top candidate: `wshobson/agents@database-migration`

- **What it is**: a general-purpose skill for executing database schema and data migrations across ORMs, with zero-downtime strategies and rollback procedures.
- **Source**: GitHub repo [wshobson/agents](https://github.com/wshobson/agents) (43.9K stars, MIT license, last push 2026-12-14).
- **Skill file**: `plugins/framework-migration/skills/database-migration/SKILL.md` (333 lines) plus `references/details.md` (additional zero-downtime blue-green and cross-database patterns). Last changed 2026-05-22.
- **Adoption**: 19.1K installs (as reported by `npx skills find`; it is the highest-ranked general database-migration skill for the query "database migration").
- **Trust checks**: skills.sh audits — Gen Agent Trust Hub: Pass, Socket: Pass, Snyk: Pass.
- **What it covers**:
  - ORM migrations with runnable examples: Sequelize, TypeORM, Prisma.
  - Schema transformations: adding columns with defaults, zero-downtime column rename (add → copy → switch code → drop old), changing column types in multiple steps on large tables.
  - Data transformations.
  - Rollback strategies: transaction-based and checkpoint/backup-table based.
  - Zero-downtime deployment (blue-green) and cross-database (PostgreSQL to MySQL) patterns in the reference file.
- **Limits**: examples are JavaScript/TypeScript-ORM-centric (Sequelize, TypeORM, Prisma). It does not give raw-PostgreSQL lock-level guidance, Django/Alembic, Kysely, or Go migration-tool workflows.
- **Page**: https://skills.sh/wshobson/agents/database-migration

### How to install

Global (user-level) install, non-interactive:

```bash
npx skills add wshobson/agents@database-migration -g -y
```

Project-level install (writes into the project's agent skill directory):

```bash
npx skills add wshobson/agents@database-migration -y
```

The form shown on skills.sh is equivalent:

```bash
npx skills add https://github.com/wshobson/agents --skill database-migration
```

Verify afterwards with `npx skills list`. The skill was not installed during this search.

## Runner-up: `affaan-m/ecc@database-migrations`

- **Source**: GitHub repo [affaan-m/ecc](https://github.com/affaan-m/ecc) (324.9K stars, MIT, last push 2026-12-19).
- **Skill file**: `skills/database-migrations/SKILL.md` (502 lines) plus two self-checking SQL examples: `examples/postgres-add-column.sql` and `examples/postgres-column-rename.sql`. Last changed 2026-11-16.
- **Adoption**: 15.9K installs in `npx skills find` (the skills.sh page showed 9.3K; the two counters disagree).
- **Trust checks**: all three audits pass.
- **Why it is a strong alternative**: it is more thorough and more production-oriented than the top pick — core principles and a migration safety checklist; raw PostgreSQL patterns (ADD COLUMN locks and rewrites, `CREATE INDEX CONCURRENTLY`, expand/contract rename with batched backfills and parity checks, batched large-table updates with `SKIP LOCKED`); workflows for Prisma, Drizzle, Kysely, Django and golang-migrate; a zero-downtime phase timeline; and an anti-pattern table. It includes runnable, self-checking SQL examples.
- **Install**:

```bash
npx skills add affaan-m/ecc@database-migrations -g -y
```

- **Page**: https://skills.sh/affaan-m/ecc/database-migrations

## Other candidates considered

| Skill | Installs | Source stars | Fit |
| --- | --- | --- | --- |
| `addyosmani/agent-skills@deprecation-and-migration` | 86.4K | 125.7K | General deprecation/migration skill (systems, APIs, features); includes a substantial database schema expand/contract section, but DB schema migration is only one part. MIT, audits pass. |
| `convex/agent-skills@convex-migration-helper` | 93.8K | 70 | Convex-only schema and data migrations; not general. |
| `prisma/skills@prisma-postgres-upgrade` | 68.7K | 87 | Prisma ORM 6/7 to 8 upgrade; not schema migrations in general. |
| `supabase/agent-skills@supabase-postgres-best-practices` | 525.5K | — | General Postgres best practices (schema design, RLS, indexing); not migration-specific. |
| `planetscale/database-skills@mysql` | 9.8K | 760 | General MySQL skill; production-safe changes and rollback; not migration-specific. |
| `timescale/pg-aiguide@postgres-database-migration` | 364 | 1.9K | Dedicated PostgreSQL schema migration skill (DDL lock reference, risk assessment, safe execution); narrow to Postgres. Apache-2.0, audits pass. |
| `microsoft/microsoft-sql@schema-migrations-safely` | 115 | 83 | Official Microsoft; applying schema changes to a live Azure SQL Database. Narrow to Azure SQL. |
| `schemavaults/dbh@database-migrations` | 108 | 1 | Tool-specific for `@schemavaults/dbh` (Kysely); 1-star repo. Not general enough. |
| `wu529778790/shenzjd-skills@db-migration-helper` | 1.1K | 6 | Chinese-language skill generating forward-compatible migration SQL for MySQL/PostgreSQL/SQLite; Snyk audit FAIL, 6-star repo. |
| `fastapi-pydantic-kit.surge.sh@fastapi-alembic-migrations` | 24.3K | — | FastAPI/Alembic-specific, hosted under a `surge.sh` pseudo-owner; page content did not render when checked. Not verified. |

## Search method

- `npx skills find` with queries: "database schema migration", "schema migration", "database migration", "alembic", "flyway", "prisma migrate", "postgres migration", "zero downtime migration", "sql migration", "expand contract".
- Candidate SKILL.md files, repo metadata (stars, license, last push, last commit on the skill path) and audit status were checked directly against GitHub and skills.sh.
- `npx skills add <repo> --list` confirmed both top repos are discoverable through the CLI (186 skills in wshobson/agents, 330 in affaan-m/ecc).
- Selection criteria: adoption (1K+ installs preferred), source reputation (repo stars and maintainer), security audit results, and how well the skill matches general database schema migrations rather than one tool or vendor.

## Not verified

- The top candidate was not installed or run; its description is based on reading the SKILL.md and reference file from GitHub.
- Install counts are as reported by `npx skills find` at search time; skills.sh pages can show different numbers (see the runner-up).
- No skill tells you which migration tool your project already uses; pick a skill by stack (the top pick leans JS/TS ORMs, the runner-up covers raw Postgres plus several tools, and the Timescale/Microsoft skills are PostgreSQL/Azure SQL specific).
