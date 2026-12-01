import logging
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from extract import extract
from transform import transform
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)

load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_PORT = os.getenv("DB_PORT")
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")

DB_URL = f"postgresql+psycopg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(DB_URL)

def load(df):
    try:
        df.to_sql(
            "gempa",
            con=engine,
            schema="staging",
            if_exists="append",
            index=False
        )
        logger.info("load berhasil: %s", len(df))
    except SQLAlchemyError as e:
        logger.error("database error: %s", e)
        raise

if __name__ == "__main__":

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    
    raw = extract()
    clean = transform(raw)
    load(clean)