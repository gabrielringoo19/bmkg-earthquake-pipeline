import logging
import requests

logger = logging.getLogger(__name__)

def extract():
    try:
        response = requests.get("https://data.bmkg.go.id/DataMKG/TEWS/gempaterkini.json", timeout=10)
        response.raise_for_status()
        data = response.json()
        gempa = data["Infogempa"]["gempa"]
        logger.info("Extract berhasil: %s gempa", len(gempa))
        return gempa
    except requests.exceptions.RequestException as e:
        logger.error("Gagal ambil data dari BMKG: %s", e)
        raise
    except KeyError as e:
        logger.error("Struktur JSON BMKG berubah, kunci tidak ada: %s", e)
        raise
    
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    raw = extract()
    print(raw)
