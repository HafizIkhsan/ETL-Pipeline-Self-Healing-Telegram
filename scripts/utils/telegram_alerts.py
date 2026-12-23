from dotenv import load_dotenv
import requests
import os
import logging

load_dotenv()

def send_telegram_alert(message):
    """
    Send an alert message to a specified Telegram chat using a bot.

    Args:
        message (str): The message to be sent to the Telegram chat.
    """
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": message}
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()  # Raise an error for bad responses
    except requests.exceptions.RequestException as e:
        logging.error(f"Failed to send Telegram alert: {e}")