from app import create_app, db
from app.models.models import Bus, ParkingSlot, ParkingSession
import json

app = create_app()

with app.app_context():
    try:
        print("Testing internal entry logic...")
        plate = "TEST999"
        bus = Bus.query.filter_by(plaque_immatriculation=plate).first()
        if not bus:
            bus = Bus(plaque_immatriculation=plate)
            db.session.add(bus)
            db.session.commit()
            print(f"Bus {plate} created.")
        
        slot = ParkingSlot.query.filter_by(is_occupied=False).first()
        if not slot:
            print("No slots available")
        else:
            print(f"Using slot {slot.slot_number}")
            slot.is_occupied = True
            slot.current_bus_id = bus.id
            
            session = ParkingSession(bus_id=bus.id, slot_id=slot.id)
            db.session.add(session)
            db.session.commit()
            print("Entry commit successful!")
            
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
