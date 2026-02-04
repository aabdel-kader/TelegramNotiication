from __future__ import annotations

from loguru import logger
from telegram import Bot
from telegram.error import TelegramError
import httpx

from config import get_settings
from ride import RideNotification


def _build_message(payload: RideNotification) -> str:
    return (
        "New ride booking\n"
        f"Name: {payload.name}\n"
        f"Phone: {payload.phone}\n"
        f"Email: {payload.email}\n"
        f"From: {payload.pickup_location}\n"
        f"To: {payload.destination_location}\n"
        f"Date: {payload.ride_date}\n"
        f"Time: {payload.ride_time}\n"
        f"Passengers: {payload.passengers}\n"
        f"Payment: {payload.payment_method}\n"
        f"Notes: {payload.notes}"
    )


async def send_telegram_notification(payload: RideNotification) -> None:
    """
    Sends a message to the configured Telegram chat using python-telegram-bot.
    """
    settings = get_settings()
    chat_id = settings.manager_telegram_id or settings.telegram_chat_id
    
    if not settings.telegram_bot_token or not chat_id:
        logger.warning("Telegram credentials not configured. Skipping notification.")
        return

    try:
        bot = Bot(token=settings.telegram_bot_token)
        message = _build_message(payload)
        await bot.send_message(chat_id=chat_id, text=message)
        logger.info(f"Telegram notification sent to {chat_id}")
    except TelegramError as e:
        logger.error(f"Failed to send Telegram notification: {e}")
        raise e
    except Exception as e:
        logger.error(f"Unexpected error sending Telegram notification: {e}")
        raise e


async def send_telegram_photo_notification(payload: RideNotification, image_path: str) -> None:
    """
    Sends a photo with a caption to the configured Telegram chat using python-telegram-bot.
    """
    settings = get_settings()
    chat_id = settings.manager_telegram_id or settings.telegram_chat_id
    
    if not settings.telegram_bot_token or not chat_id:
        logger.warning("Telegram credentials not configured. Skipping notification.")
        return

    try:
        bot = Bot(token=settings.telegram_bot_token)
        message = _build_message(payload)
        with open(image_path, "rb") as photo:
            await bot.send_photo(chat_id=chat_id, photo=photo, caption=message)
        logger.info(f"Telegram photo notification sent to {chat_id}")
    except TelegramError as e:
        logger.error(f"Failed to send Telegram photo notification: {e}")
        raise e
    except Exception as e:
        logger.error(f"Unexpected error sending Telegram photo notification: {e}")
        raise e


async def send_telegram_video_notification(payload: RideNotification, video_path: str) -> None:
    """
    Sends a video with a caption to the configured Telegram chat using python-telegram-bot.
    """
    settings = get_settings()
    chat_id = settings.manager_telegram_id or settings.telegram_chat_id
    
    if not settings.telegram_bot_token or not chat_id:
        logger.warning("Telegram credentials not configured. Skipping notification.")
        return

    try:
        bot = Bot(token=settings.telegram_bot_token)
        message = _build_message(payload)
        with open(video_path, "rb") as video:
            await bot.send_video(chat_id=chat_id, video=video, caption=message)
        logger.info(f"Telegram video notification sent to {chat_id}")
    except TelegramError as e:
        logger.error(f"Failed to send Telegram video notification: {e}")
        raise e
    except Exception as e:
        logger.error(f"Unexpected error sending Telegram video notification: {e}")
        raise e

def send_telegram_notification_sync(payload: RideNotification) -> None:
    """
    Synchronous version using urllib with curl fallback to be extremely robust.
    """
    import urllib.request
    import json
    import subprocess
    
    settings = get_settings()
    chat_id = settings.manager_telegram_id or settings.telegram_chat_id
    
    if not settings.telegram_bot_token or not chat_id:
        logger.warning("Telegram credentials not configured. Skipping.")
        return

    message = _build_message(payload)
    url = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage"
    payload_data = {"chat_id": chat_id, "text": message}
    
    # Try urllib (Fastest)
    try:
        data = json.dumps(payload_data).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as response:
            logger.info(f"Telegram sent via urllib to {chat_id}")
            return
    except Exception as e:
        # If it's the specific SSL error, try curl immediately and silently
        if "SSL" in str(e) or "unknown error" in str(e):
            logger.debug(f"urllib SSL quirk hit, falling back to curl...")
        else:
            logger.warning(f"urllib failed: {e}. Trying curl...")

    # Fallback to curl (Most Robust)
    try:
        cmd = [
            "curl", "-s", "-X", "POST", url,
            "-H", "Content-Type: application/json",
            "-d", json.dumps(payload_data)
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        if result.returncode == 0:
            logger.info(f"Telegram sent via curl to {chat_id}")
        else:
            logger.error(f"curl fallback failed: {result.stderr}")
            raise Exception(f"curl failed: {result.stderr}")
    except Exception as final_e:
        logger.error(f"Telegram notification fully failed: {final_e}")
        raise final_e


def send_telegram_photo_notification_sync(payload: RideNotification, image_path: str) -> None:
    """
    Synchronous version using curl to send a photo with a caption.
    """
    import subprocess
    import json
    import os
    
    settings = get_settings()
    chat_id = settings.manager_telegram_id or settings.telegram_chat_id
    
    if not settings.telegram_bot_token or not chat_id:
        logger.warning("Telegram credentials not configured. Skipping.")
        return

    if not os.path.exists(image_path):
        logger.error(f"Image not found at {image_path}. Falling back to text-only.")
        send_telegram_notification_sync(payload)
        return

    message = _build_message(payload)
    url = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendPhoto"
    
    try:
        # Use curl -F for multipart form data
        cmd = [
            "curl", "-s", "-X", "POST", url,
            "-F", f"chat_id={chat_id}",
            "-F", f"photo=@{image_path}",
            "-F", f"caption={message}"
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            logger.info(f"Telegram photo sent via curl to {chat_id}")
        else:
            logger.error(f"curl photo failure: {result.stderr}")
            send_telegram_notification_sync(payload)
    except Exception as e:
        logger.error(f"Unexpected error sending Telegram photo sync: {e}")
        send_telegram_notification_sync(payload)


def send_telegram_video_notification_sync(payload: RideNotification, video_path: str) -> None:
    """
    Synchronous version using curl to send a video with a caption.
    """
    import subprocess
    import os
    
    settings = get_settings()
    chat_id = settings.manager_telegram_id or settings.telegram_chat_id
    
    if not settings.telegram_bot_token or not chat_id:
        logger.warning("Telegram credentials not configured. Skipping.")
        return

    if not os.path.exists(video_path):
        logger.error(f"Video not found at {video_path}. Falling back to text-only.")
        send_telegram_notification_sync(payload)
        return

    message = _build_message(payload)
    url = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendVideo"
    
    try:
        # Use curl -F for multipart form data
        cmd = [
            "curl", "-s", "-X", "POST", url,
            "-F", f"chat_id={chat_id}",
            "-F", f"video=@{video_path}",
            "-F", f"caption={message}"
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60) # Videos might take longer
        if result.returncode == 0:
            logger.info(f"Telegram video sent via curl to {chat_id}")
        else:
            logger.error(f"curl video failure: {result.stderr}")
            send_telegram_notification_sync(payload)
    except Exception as e:
        logger.error(f"Unexpected error sending Telegram video sync: {e}")
        send_telegram_notification_sync(payload)


if __name__ == "__main__":
    send_telegram_photo_notification_sync(RideNotification(
        ride_id="00000000-0000-0000-0000-000000000001",
        name="Ahmed Mohamed Hassan",
        phone="+201000000000",
        email="ahmed@example.com",
        pickup_location="Cairo",
        destination_location="Giza",
        ride_date="2022-01-01",
        ride_time="12:00",
        passengers=1,
        payment_method="cash",
        notes="Test"
    ), "log.png")
