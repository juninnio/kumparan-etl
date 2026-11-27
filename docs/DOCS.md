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


Stack:
- Dagster (Orchestrator)
- dbt (data modelling)
- BigQuery (data warehouse)
- Airbyte(Ingestion)
- NeonDB (Cloud SQL)


Problems / Problem assumptions:
1. Backfill size is too big
Airbyte handles this naturally by batching/chunking on read and write.

