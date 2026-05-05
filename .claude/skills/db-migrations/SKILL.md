---
name: db-migrations
description: Use when writing or reviewing Alembic migrations, SQLAlchemy schema changes, or any DDL — covers safety patterns (locks, backfills, rollback) for production Postgres. Triggers when files under `alembic/versions/` or `domain/*/models.py` change.
allowed-tools: Read, Edit, Glob, Grep, Bash(alembic:*)
---

# Database migration skill

Production migrations are the highest-stakes commits in this codebase. A bad one locks tables, blocks deploys, or loses data.

## The three rules

1. **Online safety first.** Migrations run against a live database. Any DDL that takes an `ACCESS EXCLUSIVE` lock for more than ~1 second is a production incident waiting to happen.
2. **Never combine schema and data changes** in one migration. Schema first; backfill in a follow-up; constraints last.
3. **Always reversible** unless the user explicitly opts in to one-way. `downgrade()` must work.

## Postgres locking cheat sheet

| Operation                                | Lock                        | Safe? |
| ---------------------------------------- | --------------------------- | ----- |
| `CREATE TABLE`                           | none on existing tables     | yes   |
| `CREATE INDEX CONCURRENTLY`              | ShareUpdateExclusive        | yes (slow) |
| `CREATE INDEX` (regular)                 | Share                       | NO — blocks writes |
| `ALTER TABLE ADD COLUMN` (no default)    | AccessExclusive (brief)     | yes (PG 11+) |
| `ALTER TABLE ADD COLUMN ... DEFAULT ...` | AccessExclusive (rewrite)   | NO — rewrites whole table on PG <11 |
| `ALTER TABLE ADD COLUMN ... NOT NULL`    | AccessExclusive             | NO — scans table |
| `ALTER TABLE DROP COLUMN`                | AccessExclusive (brief)     | yes |
| `ALTER TABLE ALTER COLUMN TYPE`          | AccessExclusive (rewrite)   | usually NO |
| `ADD CONSTRAINT ... NOT VALID`           | brief lock                  | yes |
| `VALIDATE CONSTRAINT`                    | ShareUpdateExclusive        | yes |

When in doubt: assume any `ALTER TABLE` against a multi-million-row table needs a multi-step migration.

## The canonical patterns

### Adding a NOT NULL column to a populated table

```python
# Migration 1: add nullable
op.add_column("users", sa.Column("status", sa.String(), nullable=True))

# Application deploy: app reads + writes "status", tolerates NULL.

# Migration 2 (separate PR): backfill
op.execute("UPDATE users SET status = 'active' WHERE status IS NULL")
# For large tables, batch this — see "Batched backfills" below.

# Migration 3: enforce NOT NULL
op.execute("ALTER TABLE users ADD CONSTRAINT users_status_not_null CHECK (status IS NOT NULL) NOT VALID")
op.execute("ALTER TABLE users VALIDATE CONSTRAINT users_status_not_null")
op.alter_column("users", "status", nullable=False)
op.execute("ALTER TABLE users DROP CONSTRAINT users_status_not_null")
```

### Renaming a column

Don't. Renames are not safe across rolling deploys. Instead:
1. Add new column.
2. Backfill from old to new.
3. Application writes both columns.
4. Application reads from new.
5. Drop old column.

5 separate PRs, ~5 deploys. Boring. Safe.

### Adding an index on a large table

```python
def upgrade() -> None:
    op.execute("CREATE INDEX CONCURRENTLY ix_users_email ON users (email)")

def downgrade() -> None:
    op.execute("DROP INDEX CONCURRENTLY ix_users_email")
```

`CREATE INDEX CONCURRENTLY` cannot run inside a transaction. Configure Alembic with `transaction_per_migration=True` in `env.py` for this revision, or use a raw connection.

### Batched backfills

For tables over ~100k rows, do not `UPDATE ... WHERE ...` in one statement — it locks rows for the duration. Batch:

```python
def upgrade() -> None:
    conn = op.get_bind()
    while True:
        result = conn.execute(sa.text("""
            UPDATE users SET status = 'active'
            WHERE id IN (
                SELECT id FROM users WHERE status IS NULL LIMIT 1000
            )
        """))
        if result.rowcount == 0:
            break
```

For very large tables, do the backfill in a worker task instead of a migration.

## Reviewing a generated migration

When `make migrate` autogenerates a migration, **always read it before applying.** Check:

1. The diff matches what you intended. Alembic sometimes invents reorderings.
2. No `op.drop_table` or `op.drop_column` you didn't intend (often happens when models.py is missing an import).
3. `server_default` matches your model — Alembic's diff for defaults is unreliable.
4. Type changes don't trigger a table rewrite.
5. New indexes use `postgresql_concurrently=True` if the table has data.

## Writing a manual migration

```bash
uv run alembic revision -m "add_users_status_column"
```

Then write `upgrade()` and `downgrade()` by hand. Test with:

```bash
uv run alembic upgrade head
uv run alembic downgrade -1
uv run alembic upgrade head    # must be idempotent
```

## Output format when reviewing

```
## Migration review — <revision id>

### Safety
- Locks: <table> for <est duration>
- Online safe: yes / no — <why>
- Reversible: yes / no

### Issues
- <file:line> — <issue> — <fix>

### Suggested rollout
1. ...
2. ...
```
