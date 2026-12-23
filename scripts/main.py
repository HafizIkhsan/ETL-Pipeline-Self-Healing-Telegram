from utils import connection, telegram_alerts
from etl import extract, transform, load
import logging
import time

MAX_RETRIES = 3

def pipelines():
    """
    Execute the ETL pipeline: Extract, Transform, and Load data.
    """

    # Step 1: Extract data
    extracted_data = extract.extract_data()
    if extracted_data is None:
        print("Data extraction failed. Exiting the pipeline.")
        return

    # Step 2: Transform data
    clean_data, quarantine_data = transform.transform_data(extracted_data)
    if len(quarantine_data) > 0:
        print(f"Quarantine data found: {len(quarantine_data)} records. Sending alert.")
        send_telegram_alert(f"Quarantine data found: {len(quarantine_data)} records.")

    # Step 3: Load data into PostgreSQL
    conn = connection.create_db_engine()
    if conn is None:
        print("Database connection failed. Exiting the pipeline.")
        return
    else:
        load.load_data_to_postgres(clean_data, "currency_rates", conn)
        conn.close()

def main():
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            logging.info(f"Pipeline attempt {attempt} of {MAX_RETRIES}")
            pipelines()

            if attempt > 1:
                logging.info(f"Pipeline succeeded on attempt {attempt}.")
                telegram_alerts.send_telegram_alert(f"Pipeline succeeded on attempt {attempt}.")
            return

        except Exception as e:
            logging.error(f"Pipeline attempt {attempt} failed with error: {e}")
            if attempt < MAX_RETRIES:
                delay = 2 ** attempt  # Exponential backoff
                logging.info(f"Retrying in {delay} seconds...")
                telegram_alerts.send_telegram_alert(f"Pipeline attempt {attempt} failed. Retrying in {delay} seconds. Error: {e}")
                time.sleep(delay)
            else:
                logging.error("Max retries reached. Exiting the pipeline.")
                telegram_alerts.send_telegram_alert(f"Pipeline failed after {MAX_RETRIES} attempts. Error: {e}")

if __name__ == "__main__":
    main()