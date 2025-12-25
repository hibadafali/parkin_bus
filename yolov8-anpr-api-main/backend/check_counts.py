from app import db, create_app
from app.models.models import ParkingSlot, Bus

app = create_app()
with app.app_context():
    s_count = ParkingSlot.query.count()
    b_count = Bus.query.count()
    print(f"Total Slots: {s_count}")
    print(f"Total Buses: {b_count}")
