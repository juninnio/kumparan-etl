import dagster as dg

hourly_job = dg.define_asset_job(
    name="hourly_pipeline",
    selection="*",
    description="Hourly Sync Airbyte -> dbt -> Bigquery"
)

hourly_schedule = dg.ScheduleDefinition(
    cron_schedule="0 * * * *",
    job=hourly_job,
    default_status=dg.DefaultScheduleStatus.RUNNING
)
