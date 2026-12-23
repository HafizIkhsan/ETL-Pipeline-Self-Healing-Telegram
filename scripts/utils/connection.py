from dotenv import load_dotenv
import psycopg2
import logging
import os

load_dotenv()

def create_db_engine():
    """
    Create a connection to the PostgreSQL database using psycopg2.
    
    Returns:
        psycopg2.extensions.connection: A connection object to the PostgreSQL database.
    """

    DB_HOST=os.getenv("POSTGRES_HOST")
    DB_PORT=os.getenv("POSTGRES_PORT")
    DB_NAME=os.getenv("POSTGRES_DB")
    DB_USER=os.getenv("POSTGRES_USER")
    DB_PASSWORD=os.getenv("POSTGRES_PASSWORD")
    
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
        logging.info("Database connection established successfully.")
        return conn
    except Exception as e:
        logging.error(f"Error connecting to the database: {e}")
        raise

if __name__ == "__main__":
    conn = create_db_engine()
    if conn:
        print("Database connection established successfully.")
        conn.close()
    else:
        print("Failed to establish database connection.")