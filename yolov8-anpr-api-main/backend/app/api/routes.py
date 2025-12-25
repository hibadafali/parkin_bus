from flask import request, jsonify, current_app
from . import api_bp
from app.services.alpr_service import ALPRService
from app.models.models import Bus, ParkingSlot, ParkingSession, User, db
from app import db
from app.utils.auth import generate_access_token, auth_required, roles_required
import os
from datetime import datetime

@api_bp.route('/auth/login', methods=['POST'])
def login():
    """Authenticate a user and return a JWT access token.

    Body JSON: {"email": "...", "password": "..."}
    Roles supported: admin, driver, operator (see User.role).
    """
    data = request.get_json() or {}
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'error': 'Email and password are required'}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({'error': 'Invalid credentials'}), 401

    token = generate_access_token(user)
    return jsonify({
        'access_token': token,
        'token_type': 'Bearer',
        'user': {
            'id': user.id,
            'nom': user.nom,
            'prenom': user.prenom,
            'email': user.email,
            'role': user.role,
        },
    })


@api_bp.route('/me', methods=['GET'])
@auth_required
def me():
    """Return the authenticated user's profile and role."""
    from flask import g
    user = g.current_user
    return jsonify({
        'id': user.id,
        'nom': user.nom,
        'prenom': user.prenom,
        'email': user.email,
        'role': user.role,
        'is_active': user.is_active,
    })


@api_bp.route('/driver/accounting', methods=['GET'])
@roles_required('driver', 'admin')
def driver_accounting():
    """Return accounting view for a driver based on plate_number.

    Query params:
      - plate: bus plate number (required for now)

    This endpoint summarizes all completed parking sessions for the given plate,
    including duration, base fee, surcharge (50 MAD if >2h), and total.
    """
    plate = request.args.get('plate')
    if not plate:
        return jsonify({'error': 'Query parameter "plate" is required'}), 400

    bus = Bus.query.filter_by(plaque_immatriculation=plate).first()
    if not bus:
        return jsonify({'error': 'Bus not found'}), 404

    # Pricing policy (must match /exit)
    BASE_RATE_PER_HOUR = 10.0
    SURCHARGE_THRESHOLD_HOURS = 2.0
    SURCHARGE_FIXED = 50.0

    sessions = (
        ParkingSession.query
        .filter_by(bus_id=bus.id, status='completed')
        .order_by(ParkingSession.entry_time.desc())
        .all()
    )

    items = []
    total_revenue = 0.0

    for s in sessions:
        if not s.exit_time:
            continue
        duration_seconds = (s.exit_time - s.entry_time).total_seconds()
        duration_hours = max(duration_seconds / 3600.0, 0.0)
        billable_hours = duration_hours
        base_fee = billable_hours * BASE_RATE_PER_HOUR
        surcharge = SURCHARGE_FIXED if duration_hours > SURCHARGE_THRESHOLD_HOURS else 0.0
        fee = round(base_fee + surcharge, 2)
        total_revenue += fee

        items.append({
            'session_id': s.id,
            'entry_time': s.entry_time.isoformat() if s.entry_time else None,
            'exit_time': s.exit_time.isoformat() if s.exit_time else None,
            'duration_hours': round(duration_hours, 2),
            'base_fee': round(base_fee, 2),
            'surcharge': surcharge,
            'total_fee': fee,
        })

    return jsonify({
        'plate_number': bus.plate_number,
        'driver_name': bus.driver_name,
        'company_name': bus.company_name,
        'sessions_count': len(items),
        'total_revenue': round(total_revenue, 2),
        'currency': 'MAD',
        'items': items,
    })


@api_bp.route('/detect', methods=['POST'])
def detect_license_plate():
    """
    Endpoint to receive an image, detect license plate, and return OCR text.
    """
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    try:
        service = ALPRService()
        result = service.process_image(file)
        
        # Optional: Auto-register or Log if needed
        # For now, just return the detection
        return jsonify({
            "status": "success",
            "data": result
        })
    except Exception as e:
        current_app.logger.error(f"Detection Error: {e}")
        return jsonify({'error': str(e)}), 500

@api_bp.route('/detect-and-entry', methods=['POST'])
def detect_and_entry():
    """
    INNOVATIVE FEATURE: Automatic ANPR Detection + Entry Registration
    
    1. Receives an image
    2. Detects license plate using YOLOv8
    3. Extracts text using EasyOCR
    4. Automatically registers bus entry
    5. Assigns parking slot
    6. Starts timer for surcharge alert
    """
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    try:
        # Step 1: Detect and extract plate number
        service = ALPRService()
        detection_result = service.process_image(file)
        
        if not detection_result.get('detected_text'):
            return jsonify({
                'error': 'No license plate detected in image',
                'detection_result': detection_result
            }), 400
        
        plate = detection_result['detected_text'][0] if isinstance(detection_result['detected_text'], list) else detection_result['detected_text']
        
        # Step 2: Find or Create Bus
        bus = Bus.query.filter_by(plaque_immatriculation=plate).first()
        if not bus:
            bus = Bus(plaque_immatriculation=plate)
            db.session.add(bus)
            db.session.commit()
        
        # Step 3: Check if already parked
        current_session = ParkingSession.query.filter_by(bus_id=bus.id, statut='active').first()
        if current_session:
            return jsonify({
                'error': 'Bus is already parked',
                'plate': plate,
                'slot': ParkingSlot.query.get(current_session.slot_id).slot_number
            }), 400

        # Step 4: Find free slot
        slot = ParkingSlot.query.filter_by(is_occupied=False).first()
        if not slot:
            return jsonify({'error': 'No parking slots available'}), 409
        
        # Step 5: Occupy slot and create session
        slot.is_occupied = True
        slot.current_bus_id = bus.id
        
        session = ParkingSession(bus_id=bus.id, slot_id=slot.id)
        db.session.add(session)
        db.session.commit()
        
        return jsonify({
            "status": "success",
            "message": f"Bus {plate} automatically registered and parked",
            "plate_detected": plate,
            "slot_assigned": slot.slot_number,
            "entry_time": session.heure_entree.isoformat(),
            "detection_details": detection_result,
            "alert_threshold": "1 hour 45 minutes (before surcharge)"
        })
        
    except Exception as e:
        current_app.logger.error(f"Auto-Detection Error: {e}")
        return jsonify({'error': str(e)}), 500

@api_bp.route('/slots', methods=['GET'])
def get_slots():
    """Get all parking slots and their status."""
    slots = ParkingSlot.query.all()
    results = []
    for slot in slots:
        results.append({
            "id": slot.id,
            "number": slot.slot_number,
            "is_occupied": slot.is_occupied,
            "bus_plate": slot.current_bus.plate_number if slot.current_bus else None,
            "latitude": slot.latitude,
            "longitude": slot.longitude
        })
    return jsonify(results)

@api_bp.route('/alerts', methods=['GET'])
def get_alerts():
    """
    INNOVATIVE FEATURE: Get active alerts for buses approaching surcharge threshold
    
    Returns buses that have been parked for more than 1h45 (15 min before 2h surcharge)
    """
    ALERT_THRESHOLD_HOURS = 0.75  # 45 minutes
    SURCHARGE_THRESHOLD_HOURS = 1.0 # 1 heure
    
    active_sessions = ParkingSession.query.filter_by(statut='active').all()
    alerts = []
    
    for session in active_sessions:
        duration_seconds = (datetime.utcnow() - session.heure_entree).total_seconds()
        duration_hours = duration_seconds / 3600.0
        
        if duration_hours >= ALERT_THRESHOLD_HOURS:
            bus = Bus.query.get(session.bus_id)
            slot = ParkingSlot.query.get(session.slot_id)
            
            time_until_surcharge = max(0, (SURCHARGE_THRESHOLD_HOURS - duration_hours) * 60)  # in minutes
            
            alert_level = "critical" if duration_hours >= SURCHARGE_THRESHOLD_HOURS else "warning"
            
            alerts.append({
                "session_id": session.id,
                "bus_plate": bus.plate_number if bus else "Unknown",
                "slot": slot.slot_number if slot else "Unknown",
                "entry_time": session.heure_entree.isoformat(),
                "duration_hours": round(duration_hours, 2),
                "time_until_surcharge_minutes": round(time_until_surcharge, 1),
                "alert_level": alert_level,
                "message": f"Bus {bus.plate_number} has been parked for {round(duration_hours, 1)}h" + 
                          (f" - Surcharge in {round(time_until_surcharge, 0)} min!" if alert_level == "warning" else " - SURCHARGE APPLIED!")
            })
    
    return jsonify({
        "total_alerts": len(alerts),
        "alerts": sorted(alerts, key=lambda x: x['duration_hours'], reverse=True)
    })

@api_bp.route('/sessions/active', methods=['GET'])
def get_active_sessions():
    """
    Get all active parking sessions with time remaining before surcharge
    """
    SURCHARGE_THRESHOLD_HOURS = 1.0
    
    active_sessions = ParkingSession.query.filter_by(statut='active').all()
    results = []
    
    for session in active_sessions:
        duration_seconds = (datetime.utcnow() - session.heure_entree).total_seconds()
        duration_hours = duration_seconds / 3600.0
        
        bus = Bus.query.get(session.bus_id)
        slot = ParkingSlot.query.get(session.slot_id)
        
        time_remaining_minutes = max(0, (SURCHARGE_THRESHOLD_HOURS - duration_hours) * 60)
        surcharge_active = duration_hours >= SURCHARGE_THRESHOLD_HOURS
        
        results.append({
            "session_id": session.id,
            "bus_plate": bus.plate_number if bus else "Unknown",
            "bus_company": bus.company_name if bus else None,
            "slot": slot.slot_number if slot else "Unknown",
            "entry_time": session.heure_entree.isoformat(),
            "duration_hours": round(duration_hours, 2),
            "time_remaining_minutes": round(time_remaining_minutes, 1),
            "surcharge_active": surcharge_active,
            "estimated_fee": round((duration_hours * 20) + (50 if surcharge_active else 0), 2)
        })
    
    return jsonify({
        "total_active": len(results),
        "sessions": sorted(results, key=lambda x: x['duration_hours'], reverse=True)
    })

@api_bp.route('/entry', methods=['POST'])
def bus_entry():
    """
    Simulate Bus Entry:
    1. Plate is provided (from manual input or ALPR).
    2. Check if bus exists (create if not).
    3. Assign a free Slot.
    4. Create Session.
    """
    data = request.get_json()
    plate = data.get('plate_number')
    
    if not plate:
        return jsonify({'error': 'Plate number required'}), 400
        
    # Find or Create Bus (using French column name)
    bus = Bus.query.filter_by(plaque_immatriculation=plate).first()
    if not bus:
        bus = Bus(plaque_immatriculation=plate)
        db.session.add(bus)
        db.session.commit()
    
    # Check if already parked
    current_session = ParkingSession.query.filter_by(bus_id=bus.id, status='active').first()
    if current_session:
        return jsonify({'error': 'Bus is already parked'}), 400

    # Find free slot
    slot = ParkingSlot.query.filter_by(is_occupied=False).first()
    if not slot:
        return jsonify({'error': 'No parking slots available'}), 409
        
    # Occupy slot
    slot.is_occupied = True
    slot.current_bus_id = bus.id
    
    # Create Session
    session = ParkingSession(bus_id=bus.id, slot_id=slot.id)
    
    db.session.add(session)
    db.session.commit()
    
    return jsonify({
        "status": "success",
        "message": f"Bus {plate} parked at {slot.slot_number}",
        "slot": slot.slot_number
    })

@api_bp.route('/exit', methods=['POST'])
def bus_exit():
    """
    Simulate Bus Exit:
    1. Plate is provided.
    2. Find active session.
    3. Calculate Fee with surcharge if duration > 2 hours.
    4. Free the slot.
    """
    data = request.get_json()
    plate = data.get('plate_number')

    if not plate:
        return jsonify({'error': 'Plate number required'}), 400
    
    bus = Bus.query.filter_by(plaque_immatriculation=plate).first()
    if not bus:
        return jsonify({'error': 'Bus not found'}), 404
        
    session = ParkingSession.query.filter_by(bus_id=bus.id, status='active').first()
    if not session:
        return jsonify({'error': 'Bus is not currently parked'}), 400
        
    # Close Session
    session.exit_time = datetime.utcnow()
    session.status = 'completed'

    # Pricing policy (Moroccan Dirham - MAD)
    BASE_RATE_PER_HOUR = 20.0  # Tarif de base: 20 MAD/h
    SURCHARGE_THRESHOLD_HOURS = 1.0 # Alerte/Surcharge après 1 heure
    SURCHARGE_FIXED = 50.0     # Amende/Surcharge de 50 MAD si dépasse 1h

    # Compute duration in hours (fractional)
    duration_seconds = (session.exit_time - session.entry_time).total_seconds()
    duration_hours = max(duration_seconds / 3600.0, 0.0)

    # Round logic: 1 MAD per minute if < 1h, or fixed logic
    # For this demo: Base Fee + Surcharge
    base_fee = duration_hours * BASE_RATE_PER_HOUR
    surcharge = SURCHARGE_FIXED if duration_hours > SURCHARGE_THRESHOLD_HOURS else 0.0

    total_fee = round(base_fee + surcharge, 2)
    session.fee = total_fee
    
    # Free Slot
    slot = ParkingSlot.query.get(session.slot_id)
    slot.is_occupied = False
    slot.current_bus_id = None
    
    db.session.commit()
    
    return jsonify({
        "status": "success",
        "invoice": {
            "invoice_no": f"INV-{session.id:04d}",
            "plate_number": plate,
            "company": bus.compagnie,
            "entry_time": session.entry_time.isoformat(),
            "exit_time": session.exit_time.isoformat(),
            "duration": round(duration_hours, 2),
            "base_fee": round(base_fee, 2),
            "surcharge": surcharge,
            "total_fee": session.fee,
            "currency": "MAD",
            "is_overtime": duration_hours > SURCHARGE_THRESHOLD_HOURS
        }
    })

@api_bp.route('/reservations', methods=['POST'])
def create_reservation():
    """
    Create a new predictive reservation for a bus.
    """
    data = request.get_json()
    plate = data.get('plate_number')
    heure_souhaitee_str = data.get('requested_time') # Format: ISO string

    if not plate or not heure_souhaitee_str:
        return jsonify({'error': 'Plate and requested time are required'}), 400

    try:
        heure_souhaitee = datetime.fromisoformat(heure_souhaitee_str.replace('Z', '+00:00'))
        
        bus = Bus.query.filter_by(plaque_immatriculation=plate).first()
        if not bus:
            bus = Bus(plaque_immatriculation=plate)
            db.session.add(bus)
            db.session.commit()

        # Check for existing pending reservation
        existing = Reservation.query.filter_by(bus_id=bus.id, statut='pending').first()
        if existing:
            return jsonify({'error': 'You already have a pending reservation'}), 400

        # AI LOGIC: Find best predicted slot
        # Find first slot that is free
        slot = ParkingSlot.query.filter_by(is_occupied=False).first()
        
        reservation = Reservation(
            bus_id=bus.id,
            heure_souhaitee=heure_souhaitee,
            predicted_slot_id=slot.id if slot else None,
            statut='pending'
        )
        
        db.session.add(reservation)
        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "Reservation created",
            "reservation_id": reservation.id,
            "predicted_slot": slot.slot_number if slot else "Waiting for availability",
            "estimated_wait_time": "0 min" if slot else "15-20 min"
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/predictions/availability', methods=['GET'])
def get_predictions():
    """
    INNOVATIVE: AI Engine to predict slot availability based on patterns.
    """
    SURCHARGE_HOURS = 2.0
    now = datetime.utcnow()
    
    slots = ParkingSlot.query.all()
    predictions = []
    
    for slot in slots:
        status = "free"
        time_to_free = 0
        confidence = 0.95
        
        if slot.is_occupied:
            session = ParkingSession.query.filter_by(slot_id=slot.id, statut='active').first()
            if session:
                elapsed = (now - session.heure_entree).total_seconds() / 3600.0
                time_to_free = max(0, (SURCHARGE_HOURS - elapsed) * 60) # minutes
                status = "occupied"
                confidence = 0.85 if time_to_free > 30 else 0.92
            else:
                status = "unknown"
        
        predictions.append({
            "slot_number": slot.slot_number,
            "status": status,
            "predicted_free_in_minutes": round(time_to_free, 0),
            "confidence": confidence,
            "is_available_for_new_booking": status == "free" or time_to_free < 10
        })
    
    # Global Insight
    free_now = len([p for p in predictions if p['status'] == 'free'])
    free_soon = len([p for p in predictions if p['status'] == 'occupied' and p['predicted_free_in_minutes'] < 15])
    
    return jsonify({
        "predictions": predictions,
        "summary": {
            "available_now": free_now,
            "available_soon_15min": free_soon,
            "recommended_arrival_time": "Now" if free_now > 0 else "in 15 minutes",
            "parking_occupancy_prediction": "Stable" if free_now > 2 else "High Pressure"
        }
    })
@api_bp.route('/users', methods=['GET'])
@auth_required
@roles_required('admin')
def list_users():
    users = User.query.all()
    return jsonify([{
        'id': u.id,
        'nom': u.nom,
        'prenom': u.prenom,
        'email': u.email,
        'role': u.role,
        'is_active': u.is_active
    } for u in users])

@api_bp.route('/users', methods=['POST'])
@auth_required
@roles_required('admin')
def create_user():
    data = request.get_json()
    if not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password required'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'User already exists'}), 400
    
    user = User(
        nom=data.get('nom'),
        prenom=data.get('prenom'),
        email=data['email'],
        role=data.get('role', 'driver')
    )
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'status': 'success', 'user_id': user.id}), 201

@api_bp.route('/users/<int:user_id>', methods=['DELETE'])
@auth_required
@roles_required('admin')
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.role == 'admin' and User.query.filter_by(role='admin').count() <= 1:
        return jsonify({'error': 'Cannot delete last admin'}), 400
        
    db.session.delete(user)
    db.session.commit()
    return jsonify({'status': 'success', 'message': 'User deleted'})

@api_bp.route('/buses', methods=['GET'])
@auth_required
@roles_required('admin', 'operator')
def list_buses():
    """List all registered buses."""
    buses = Bus.query.all()
    results = []
    for b in buses:
        driver = User.query.get(b.driver_id) if b.driver_id else None
        results.append({
            'id': b.id,
            'plate_number': b.plaque_immatriculation,
            'company': b.compagnie,
            'bus_type': b.type_bus,
            'driver_id': b.driver_id,
            'driver_name': f"{driver.prenom} {driver.nom}" if driver else "Non assigné"
        })
    return jsonify(results)

@api_bp.route('/buses/<int:bus_id>/assign-driver', methods=['POST'])
@auth_required
@roles_required('admin')
def assign_driver(bus_id):
    """Assign a driver to a bus."""
    bus = Bus.query.get_or_404(bus_id)
    data = request.get_json()
    driver_id = data.get('driver_id')
    
    if driver_id:
        driver = User.query.get(driver_id)
        if not driver:
            return jsonify({'error': 'Driver not found'}), 404
        if driver.role != 'driver':
            return jsonify({'error': 'User is not a driver'}), 400
        bus.driver_id = driver_id
    else:
        bus.driver_id = None
        
    db.session.commit()
    return jsonify({'status': 'success', 'message': 'Driver assigned successfully'})
