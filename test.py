from telegram_notifier import send_telegram_notification_sync
from ride import RideNotification

payload = RideNotification(
    ride_id="test-123",
    name="Asmaa Test",
    phone="+201000000000",
    email="asmaa@test.com",
    pickup_location="Cairo",
    destination_location="Giza",
    ride_date="2026-02-04",
    ride_time="14:00",
    passengers=2,
    payment_method="cash",
    notes="Testing telegram"
)

send_telegram_notification_sync(payload)
