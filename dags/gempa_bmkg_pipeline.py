import logging
import sys
from pathlib import Path

import pendulum
from airflow.sdk import dag, task

PROJECT_DIR = Path(__file__).resolve().parent.parent
SQL_DIR = PROJECT_DIR / "sql"
sys.path.append(str(PROJECT_DIR / "etl"))

logger = logging.getLogger(__name__)


def run_quality_check(sql_file):
    from load import engine
    from sqlalchemy import text

    sql_path = SQL_DIR / "data_quality" / sql_file
    queries = [q for q in sql_path.read_text().split(";") if q.strip()]

    with engine.connect() as conn:
        for query in queries:
            result = conn.execute(text(query))
            check_name = list(result.keys())[0]
            value = result.scalar()
            logger.info("%s = %s", check_name, value)

            if value > 0:
                raise ValueError(f"data quality gagal: {check_name} = {value}")


@dag(
    schedule="@hourly",
    start_date=pendulum.datetime(2026, 11, 30, tz="Asia/Jakarta"),
    catchup=False,
)
def gempa_bmkg_pipeline():

    @task
    def etl_to_staging():
        from extract import extract
        from transform import transform
        from load import load

        raw = extract()
        clean = transform(raw)
        load(clean)

    @task
    def check_staging():
        run_quality_check("staging_check.sql")

    @task
    def staging_to_mart():
        from load import engine
        from sqlalchemy import text

        query = (SQL_DIR / "mart" / "insert_from_staging.sql").read_text()

        with engine.begin() as conn:
            conn.execute(text(query))

    @task
    def check_mart():
        run_quality_check("mart_check.sql")

    etl_to_staging() >> check_staging() >> staging_to_mart() >> check_mart()


gempa_bmkg_pipeline()
