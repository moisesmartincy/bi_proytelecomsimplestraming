from dagster import Definitions, load_assets_from_modules
from . import assets, jobs, schedules

all_assets = load_assets_from_modules([assets])

defs = Definitions(
    assets=all_assets,
    jobs=[jobs.run_etl_pipeline],
    schedules=[schedules.etl_daily_schedule],
)
