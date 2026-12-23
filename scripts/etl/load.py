from dotenv import load_dotenv
import logging

logging.basicConfig(level=logging.INFO)

load_dotenv()

def load_data_to_postgres(df, table_name, conn):
    """
    Load data from a DataFrame into a PostgreSQL table.

    Args:
        df (pd.DataFrame): The DataFrame containing the data to load.
        table_name (str): The name of the target PostgreSQL table.
        conn: The psycopg2 connection object to the PostgreSQL database.
    """
    cursor = None
    try:
        # Create a cursor object
        cursor = conn.cursor()

        # Create the table if it doesn't exist
        create_table_query = f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            base VARCHAR(10),
            date DATE,
            quote VARCHAR(10),
            rate FLOAT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE (base, date, quote)
        );
        """
        cursor.execute(create_table_query)
        conn.commit()

        # Insert data into the table
        for index, row in df.iterrows():
            insert_query = f"""
            INSERT INTO {table_name} (base, date, quote, rate)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (base, date, quote)
            DO UPDATE SET
                rate = EXCLUDED.rate,
                updated_at = CURRENT_TIMESTAMP;
            """
            cursor.execute(insert_query, (row['base'], row['date'], row['quote'], row['rate']))
        
        conn.commit()
        logging.info(f"Data loaded successfully into {table_name}.")
        logging.info(f"Total rows loaded: {len(df)}")
    except Exception as e:
        conn.rollback()
        logging.error(f"Error loading data into PostgreSQL: {e}")
        raise e
    finally:
        if cursor:
            cursor.close()
