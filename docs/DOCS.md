# PROJECT DOCUMENTATION
Take-home project from Kumparan.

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
3. Create Connection from NeonDB to Bigquery
    mode: Incremental | Append + Deduped
    primary_key : id
    cursor: updated_at (this is considering deleted_at updates updated_at)

### NeonDB Settings
1. Create opencode role : for AI Agent to seed data.
    full permission due to local project, in prod, give least used permission
2. Create airbyte role : for Airbyte to access database.
```sql
GRANT USAGE ON SCHEMA public TO replication_user;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO replication_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO replication_user;
```

### BigQuery Settings
1. SQL files
located at `./bigquery/setup.sql`

2. IAM Roles and Permissions
Create service role with permissions for:
    - Airbyte: Data Editor, Job User, Read Session User, Data Viewer
    - dbt/dagster: Data Editor, Job User, Data Viewer

### Data Modelling
1. Raw
Raw file ingested via airbyte, added with metadata _airbyte_raw_id, _airbyte_extracted_at, _airbyte_meta, _airbyte_generation_id. Land in dev_raw for development, and raw in deployment

2. Staging
Materialized view
Usually standardization, type casting, column renaming, etc. but in this case, we only need column renaming.
    Tests:
        - Checking for null values and unique value for PK
        - Asserting that updated_at and deleted_at field cannot be earlier than created_at field
        - Asserting timestamp columns cannot be more than 2016 (starting point)

3. Marts
Materialized Incrementally
Usually business logic are developed in this stage, however none are required as per the requirements.
Incremental checks are conducted by checking updated_at and deleted_at field.
    - updated_at: checking the max in warehouse minus 3 days lookback period
    - deleted_at: checking the column is not null (null by default) minus 3 days lookback period.

## Problems/ Learnings
Problems / Problem assumptions:
1. Backfill size is too big
Airbyte handles this naturally by batching/chunking on read and write.

## AI Mistakes
1. Integer overflow in Postgres when seeding data/ inserting data under `scripts/seed_articles.py` and `scripts/insert_articles.py`<br>
-> This was caused by g (seed value/ row index to generate unique values) calculations to be bigger than allowed int4 value, so bigint is used instead.