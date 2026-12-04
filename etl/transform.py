import pandas as pd
import logging

from extract import extract

logger = logging.getLogger(__name__)

def transform(raw):
    try:
        df = pd.DataFrame(raw)
        df.columns = df.columns.str.lower()  
        df["magnitude"] = df["magnitude"].astype(float)
        df["datetime"] = pd.to_datetime(df["datetime"])
        df["tanggal"] = df["datetime"].dt.tz_convert("Asia/Jakarta").dt.date
        df["jam"] = df["jam"].str.replace(" WIB", "")
        df["jam"] = pd.to_datetime(df["jam"], format="%H:%M:%S").dt.time
        logger.info("transform berhasil jumlah: %s", len(df))
        return df
    except ValueError as e:
        logger.error(f"error format dan isi data tidak sesuai: {e}")
        raise
    except KeyError as e:
        logger.error(f"error kolom tidak di temukan: {e}")
        raise
if __name__ == "__main__":

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    raw = extract()
    clean = transform(raw)
    print(clean)
