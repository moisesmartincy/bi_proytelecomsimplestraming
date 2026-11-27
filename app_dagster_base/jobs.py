from dagster import define_asset_job, in_process_executor

run_etl_pipeline = define_asset_job(
    name="run_etl_pipeline",
    selection="*",
    executor_def=in_process_executor
)
