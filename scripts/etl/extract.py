import requests
import logging
import pandas as pd
from datetime import datetime
from pathlib import Path

URL = "https://api.frankfurter.dev/v2/rates?base=usd"

headers = {"User-Agent": "Mozilla/5.0"}

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
logname = LOG_DIR / f"extract_{datetime.now():%Y-%m-%d}.log"

logging.basicConfig(filename=str(logname),
                    filemode='a',
                    format='%(asctime)s,%(msecs)03d %(name)s %(levelname)s %(message)s',
                    datefmt='%Y-%m-%d %H:%M:%S',
                    level=logging.DEBUG)

def extract_data():
    """
    Extract data from the API and save it to a CSV file.

    Returns:
    list[dict] | None: Extracted records, or None if the request fails.
    """
    try:
        response = requests.get(URL, headers=headers, timeout=10)
        response.raise_for_status()  # Raise an error for bad responses
        data = response.json()
        pd.DataFrame(data).to_csv(
            PROJECT_ROOT / "data" / "raw" / "data.csv",
            sep=";",
            index=False,
        )
        logging.info("Data extraction successful.")
        logging.info(f"Extracted data: {len(data) if data else 0}")
        return data
    except requests.exceptions.RequestException as e:
        logging.error(f"Error during data extraction: {e}")
        return None

