from app import db, create_app
from app.models.models import Bus, ParkingSlot, ParkingSession
from datetime import datetime, timedelta
import random

app = create_app()
with app.app_context():
    # 1. Clean up existing active sessions to start fresh
    # First, free all slots
    slots = ParkingSlot.query.all()
    for slot in slots:
        slot.is_occupied = False
        slot.current_bus_id = None
    
    # Delete active sessions
    ParkingSession.query.filter_by(statut='active').delete()
    db.session.commit()

    # 2. Get some buses
    buses = Bus.query.all()
    if not buses:
        print("❌ Aucun bus trouvé en base. Veuillez d'abord insérer des bus.")
        exit()

    # 3. Get slots
    slots = ParkingSlot.query.all()
    
    # 4. Create 5-8 active sessions
    num_to_park = min(len(buses), len(slots), 8)
    selected_buses = random.sample(buses, num_to_park)
    
    for i in range(num_to_park):
        bus = selected_buses[i]
        slot = slots[i]
        
        # Varying entry times
        # 0: 30 min ago
        # 1: 1h 50 min ago (Alert threshold)
        # 2: 2h 15 min ago (Surcharge active)
        # others: random between 10 min and 3 hours
        if i == 0:
            entry_time = datetime.utcnow() - timedelta(minutes=30)
        elif i == 1:
            entry_time = datetime.utcnow() - timedelta(hours=1, minutes=50)
        elif i == 2:
            entry_time = datetime.utcnow() - timedelta(hours=2, minutes=15)
        else:
            minutes_ago = random.randint(10, 180)
            entry_time = datetime.utcnow() - timedelta(minutes=minutes_ago)

        # Occupy slot
        slot.is_occupied = True
        slot.current_bus_id = bus.id
        
        # Create session
        session = ParkingSession(
            bus_id=bus.id,
            slot_id=slot.id,
            heure_entree=entry_time,
            statut='active'
        )
        db.session.add(session)
        print(f"Parked Bus {bus.plaque_immatriculation} in Slot {slot.slot_number} (Entered at {entry_time})")

    db.session.commit()
    print(f"✅ {num_to_park} bus ont été garés avec succès pour la démonstration !")
