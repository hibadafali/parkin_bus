from app import create_app, db
from app.models.models import ParkingSlot

app = create_app()

with app.app_context():
    print("Creating database tables...")
    db.create_all()
    print("Tables created.")

    # Seed Parking Slots
    if not ParkingSlot.query.first():
        print("Seeding parking slots...")
        slots = []
        for i in range(1, 21): # Create 20 slots
            slot_num = f"A{i}"
            slots.append(ParkingSlot(slot_number=slot_num))
        
        db.session.add_all(slots)
        db.session.commit()
        print("Seeded 20 parking slots (A1-A20).")
    else:
        print("Parking slots already exist.")
