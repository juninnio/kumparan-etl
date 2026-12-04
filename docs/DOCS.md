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
---
### Airbyte Settings
1. Create NeonDB Source Connection.
2. Create Bigquery Destination Connection
3. Create Connection from NeonDB to Bigquery
    mode: Incremental | Append + Deduped
    primary_key : id
    cursor: updated_at (this is considering deleted_at updates updated_at)
---
### NeonDB Settings
1. Create opencode role : for AI Agent to seed data.
    full permission due to local project, in prod, give least used permission
2. Create airbyte role : for Airbyte to access database.
```sql
GRANT USAGE ON SCHEMA public TO replication_user;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO replication_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO replication_user;
```
---
### BigQuery Settings
1. SQL files
located at `./bigquery/setup.sql`

2. IAM Roles and Permissions
Create service role with permissions for:
    - Airbyte: Data Editor, Job User, Read Session User, Data Viewer
    - dbt/dagster: Data Editor, Job User, Data Viewer
---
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
Clustered by article_id to improve query performance with condition of where article_id clause is used.
---
## Problems/ Learnings
Problems / Problem assumptions:
1. Backfill size is too big
Airbyte handles this naturally by batching/chunking on read and write.
---
## AI Mistakes/ Misunderstandings
1. Integer overflow in Postgres when seeding data/ inserting data under `scripts/seed_articles.py` and `scripts/insert_articles.py`<br>
-> This was caused by g (seed value/ row index to generate unique values) calculations to be bigger than allowed int4 value, so bigint is used instead.

2. Advice about certain mistakes or improvements <br>
-> Some of the advice or mistakes flagged by AI is intentional or will be fixed in later stages. For example, AI suggested:
```txt
dim_articles.sql:23 — the deleted-at fallback fails on the first delete.  
max(deleted_at) is NULL until at least one deleted row exists in the mart, so the or branch cannot pick up the first soft delete. It only works today because your delete script also bumps updated_at, which the first branch catches. If any process sets only deleted_at, that row is missed.
```
However, this is irrelevant, since the script and database operations are designed internally. In production, it should also be assumed that deletion is conducted through internal app and not updating it manually.

AI also suggested:
```txt
1. Airbyte connection name mismatch can silently disable ingestion
kumparan_dagster/src/kumparan_dagster/defs/airbyte/defs.yaml:12 now selects kumparan_to_bq, but the cached workspace state (.local_defs_state/AirbyteWorkspaceComponent__.../state) still contains a connection named kumparan_to_bq_dev.
If the real connection is still ..._dev, the selector matches nothing, the Airbyte asset is never created, and hourly_job (selection="*") just runs dbt against whatever is already in BigQuery — a green run with stale data. dg dev refreshes state on load, so the rename will only take effect if the Airbyte connection was actually renamed. Verify before committing.
2. dbt build runs every test every hour, and one bad row stalls the mart
defs.yaml for dbt has no cli_args, so the default is build (confirmed in DagsterProjectComponent). Each hourly run executes the staging unique/not_null/range tests plus the mart tests. With 1M rows and staging as a view, that's repeated full scans. Worse, dbt build skips downstream nodes when a test fails, so a single duplicate/null row blocks dim_articles from updating for that hour even though the data is usable.
```
response: issue 1 is being changed to production, so its irrelevant. With issue 2, in my opinion, its still worth to run test for the new data on each pipeline run.

----

### Please let me know if there are any questions or feedbacks: [WA Link](http://wa.me/61400052965)


### Interview Feedback
1. Indexing on source table
-> very valid, advised by AI, but I missed it. Improves ingestion time since indexing in source table improves read time but increases insert/update operations

2. Partitioning in warehouse
-> valid as well, but current requirements are not clear enough for the query pattern
assumes that user usually query by article id, hence the clustering. also commented in the sql model that partitioning can be implemented based on query pattern.

3. Incremental arhitecture
-> select max from this does full scan of the table
proposes creating a table to store pipeline runs and latest timestamp.

-> current architecture does not support partial backfill since timestamp is hardcoded in incremental conditions
can be solved by injecting time variable as suggested by faza
add a new if condition in addition to the improved incremental scan, to accept backfill date/ date ranges, if needed, also update airbyte cursor to backfill date.