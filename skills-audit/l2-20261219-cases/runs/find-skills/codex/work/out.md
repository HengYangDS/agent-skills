# Database schema migrations

**Top pick: [affaan-m/ecc@database-migrations](https://skills.sh/affaan-m/ecc/database-migrations).** It focuses on changing a live schema rather than general database tuning. Its [migration guide](https://github.com/affaan-m/ECC/blob/main/skills/database-migrations/SKILL.md) covers PostgreSQL lock risks, concurrent index creation, and rollback planning, with workflows for Prisma, Drizzle, Kysely, Django, and golang-migrate.

For example, to rename a column, it shows how to write to both columns, backfill existing rows in batches, verify that the values match, and switch reads before retiring the old column. It guides your agent; it does not replace your migration tool.

## Install

The [Skills CLI](https://github.com/vercel-labs/skills#quick-start) requires Node.js 22.20 or newer. To install only this skill in the current project, run from the project root:

```sh
npx skills add https://github.com/affaan-m/ecc --skill database-migrations
```

Choose your agent when prompted. Run `npx skills list` to confirm that `database-migrations` appears in the project.

**Search evidence (2026-12-19):** `skills find database-migrations` returned this skill first with 15.9K installs. Its skills.sh page showed 9.3K. I chose it for its migration guidance rather than its install count.
