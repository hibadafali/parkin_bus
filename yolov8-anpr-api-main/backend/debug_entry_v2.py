from app import create_app, db
from app.models.models import Bus, ParkingSlot, ParkingSession
import sys

app = create_app()

with app.app_context():
    try:
        print("STEP 1: Find/Create Bus")
        plate = "DEBUG_BUS_2"
        bus = Bus.query.filter_by(plaque_immatriculation=plate).first()
        if not bus:
            bus = Bus(plaque_immatriculation=plate)
            db.session.add(bus)
            db.session.commit()
            print("✓ Bus created")
        else:
            print("✓ Bus exists")

        print("STEP 2: Find Free Slot")
        slot = ParkingSlot.query.filter_by(is_occupied=False).first()
        if not slot:
            print("✗ No slots available")
            sys.exit(0)
        print(f"✓ Found slot: {slot.slot_number} (ID: {slot.id})")

        print("STEP 3: Occupy Slot")
        slot.is_occupied = True
        slot.current_bus_id = bus.id
        
        print("STEP 4: Create Session")
        session = ParkingSession(bus_id=bus.id, slot_id=slot.id)
        db.session.add(session)
        
        print("STEP 5: Final Commit")
        db.session.commit()
        print("✅ SUCCESS!")
        
    except Exception as e:
        print(f"\n❌ ERROR CAUGHT: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
