# V2 migration

If you already have a v1 SQLite database:

1. Back up `product_rag.db`.
2. Install the new requirements.
3. `db.create_all()` will create missing tables/columns only at table level;
   it will NOT safely alter existing schemas.
4. For an existing production database use Alembic/Flask-Migrate.
5. For a learning database, deleting the old SQLite file and rerunning
   `python seed.py` is the simplest approach.

LLM settings are stored in the `Setting` table.
