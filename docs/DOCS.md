## DEFINITION
schema:
*articles*
- id
- title
- content
- published_at
- author_id
- created_at // filled when the article is created
- updated_at // updated when the article is created or is updated
- deleted_at // filled when the article got deleted

Your Task
1. Create an ETL/ELT from a Database (SQL or NoSQL) to a Data Warehouse (choose one you
are most familiar with). You could use Mage, Airflow, or any data pipeline tool that you know. [Dagster]
2. The ETL/ELT will run each hour everyday. 

Bonus
1. The ETL/ELT that you made is new, and the data that is in the database is from 2016. What
should you consider? 
    Initial Backfill size, failure mitigations/ solution

2. What if the table design is using a `hard delete` method. That means once the data is deleted,
the row is also get deleted. So the data in the data warehouse and in the database should
sync.
    Periodic full refresh. If source can be modified, Implement CDC or soft-delete in source.

## Technical Documentations
### Stack
- Dagster (Orchestrator)
- dbt (data modelling)
- BigQuery (data warehouse)
- Airbyte(Ingestion)
- NeonDB (Cloud SQL)

### Airbyte Settings
1. Create NeonDB Source Connection.
2. Create Bigquery Destination Connection

### NeonDB Settings
1. Create opencode role : for AI Agent to seed data.
2. Create airbyte role : for Airbyte to access database.

### BigQuery Settings
1. SQL files
located at `./bigquery/setup.sql`

2. IAM Roles and Permissions
Create service role with permissions for:
    - Airbyte: Data Editor, Job User, Read Session User, Data Viewer
    - dbt/dagster: Data Editor, Job User, Data Viewer


## Problems/ Learnings
Problems / Problem assumptions:
1. Backfill size is too big
Airbyte handles this naturally by batching/chunking on read and write.

## AI Mistakes
1. Integer overflow in Postgres when seeding data/ inserting data under `scripts/seed_articles.py` and `scripts/insert_articles.py`
-> This was caused by g (seed value/ row index to generate unique values) calculations to be bigger than allowed int4 value, so bigint is used instead.