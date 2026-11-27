from dagster import ScheduleDefinition
from .jobs import run_etl_pipeline

etl_daily_schedule = ScheduleDefinition(
    job=run_etl_pipeline,
    cron_schedule="0 6 * * *",
)
