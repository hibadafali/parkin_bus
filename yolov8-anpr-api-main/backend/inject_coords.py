from app import db, create_app
from app.models.models import ParkingSlot

app = create_app()
with app.app_context():
    # Example coordinates for a parking lot in Morocco (Casablanca)
    base_lat = 33.5898
    base_lon = -7.6038
    
    slots = ParkingSlot.query.all()
    for i, slot in enumerate(slots):
        # Create a small grid 5x4
        row = i // 5
        col = i % 5
        slot.latitude = base_lat + (row * 0.0001)
        slot.longitude = base_lon + (col * 0.0001)
        print(f"Assigning GPS to Slot {slot.slot_number}: {slot.latitude}, {slot.longitude}")
    
    db.session.commit()
    print("✅ Coordonnées GPS injectées !")
