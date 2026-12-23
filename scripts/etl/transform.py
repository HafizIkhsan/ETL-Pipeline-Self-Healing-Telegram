import pandas as pd
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ValidationError
from datetime import date

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

class CurrencyRate(BaseModel):
    """
    A Pydantic model representing a currency rate.
    """
    base: str
    date: date
    quote: str
    rate: float = Field(gt=0, description="The exchange rate must be greater than zero.")

def transform_data(data):
    """
    Transform the extracted data into a DataFrame and perform any necessary transformations.
    
    Args:
        data (dict): The extracted data.
    
    Returns:
        pd.DataFrame: The transformed data as a DataFrame.
    """

    df = pd.DataFrame(data)

    clean_rows = []
    quarantine_rows = []

    for index, row in df.iterrows():
        try:
            currency_rate = CurrencyRate(
                base=row['base'],
                date=row['date'],
                quote=row['quote'],
                rate=row['rate']
            )
            clean_rows.append(currency_rate.model_dump())
        except ValidationError as e:
            reasons = "; ".join([f"{err['loc'][0]}: {err['msg']}" for err in e.errors()])
            
            quarantine_record = row.to_dict()
            quarantine_record['validation_errors'] = reasons
            quarantine_rows.append(quarantine_record)

            logging.error(f"Error validating row {index}: {reasons}")
    
    pd.DataFrame(clean_rows).to_csv(
            PROCESSED_DIR / "clean_rates.csv",
            sep=";",
            index=False,
        )

    if len(quarantine_rows) > 0:
        pd.DataFrame(quarantine_rows).to_csv(
                PROCESSED_DIR / "quarantine_rates.csv",
                sep=";",
                index=False,
            )

    logging.info(f"Transformed data: {len(clean_rows)} valid rows.")
    logging.info(f"Quarantined data: {len(quarantine_rows)} invalid rows.")

    return pd.DataFrame(clean_rows), pd.DataFrame(quarantine_rows)
