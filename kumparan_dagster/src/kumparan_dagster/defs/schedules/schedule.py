import dagster as dg

hourly_job = dg.define_asset_job(
    name="hourly_pipeline",
    selection="*",
    description="Hourly Sync Airbyte -> dbt -> Bigquery"
)

_ACTIVE_RUN_STATUSES = [
    dg.DagsterRunStatus.QUEUED,
    dg.DagsterRunStatus.NOT_STARTED,
    dg.DagsterRunStatus.MANAGED,
    dg.DagsterRunStatus.STARTING,
    dg.DagsterRunStatus.STARTED,
    dg.DagsterRunStatus.CANCELING,
]


def _no_run_in_progress(context: dg.ScheduleEvaluationContext) -> bool:
    """Skip this tick if a previous hourly_pipeline run is still active."""
    active = context.instance.get_runs(
        filters=dg.RunsFilter(
            job_name=hourly_job.name,
            statuses=_ACTIVE_RUN_STATUSES,
        ),
        limit=1,
    )
    return not active


hourly_schedule = dg.ScheduleDefinition(
    cron_schedule="0 * * * *",
    job=hourly_job,
    default_status=dg.DefaultScheduleStatus.RUNNING,
    should_execute=_no_run_in_progress,
)
