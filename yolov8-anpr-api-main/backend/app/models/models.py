from app import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(255), index=True)
    prenom = db.Column(db.String(255))
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    mot_de_passe = db.Column(db.String(255))
    role = db.Column(db.String(50), default='operator')
    is_active = db.Column(db.Boolean, default=True)

    # Compatibility properties for code that uses 'username' and 'password_hash'
    @property
    def username(self):
        """Return email as username for compatibility."""
        return self.email
    
    @property
    def password_hash(self):
        """Return mot_de_passe for compatibility."""
        return self.mot_de_passe

    def set_password(self, password):
        self.mot_de_passe = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.mot_de_passe, password)

class Bus(db.Model):
    __tablename__ = 'buses'
    id = db.Column(db.Integer, primary_key=True)
    plaque_immatriculation = db.Column(db.String(50), unique=True, nullable=False, index=True)
    compagnie = db.Column(db.String(255))
    type_bus = db.Column(db.String(100))
    driver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    # Compatibility properties
    @property
    def plate_number(self):
        """Return plaque_immatriculation as plate_number for compatibility."""
        return self.plaque_immatriculation
    
    @property
    def company_name(self):
        """Return compagnie as company_name for compatibility."""
        return self.compagnie
    
    @property
    def driver_name(self):
        """Return driver info for compatibility."""
        if self.driver_id:
            driver = User.query.get(self.driver_id)
            return f"{driver.nom} {driver.prenom}" if driver else None
        return None
    
    @property
    def is_registered(self):
        """Always return True for compatibility."""
        return True

class ParkingSlot(db.Model):
    __tablename__ = 'parking_slots'
    id = db.Column(db.Integer, primary_key=True)
    slot_number = db.Column(db.String(10), unique=True, nullable=False)
    is_occupied = db.Column(db.Boolean, default=False)
    current_bus_id = db.Column(db.Integer, db.ForeignKey('buses.id'), nullable=True)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    
    # Relationship
    current_bus = db.relationship('Bus', backref='current_slot')

class ParkingSession(db.Model):
    __tablename__ = 'parkings'
    id = db.Column(db.Integer, primary_key=True)
    bus_id = db.Column(db.Integer, db.ForeignKey('buses.id'), nullable=False)
    slot_id = db.Column(db.Integer, db.ForeignKey('parking_slots.id'), nullable=False)
    heure_entree = db.Column(db.DateTime, default=datetime.utcnow)
    heure_sortie = db.Column(db.DateTime, nullable=True)
    duree = db.Column(db.Float, default=0.0)
    montant = db.Column(db.Float, default=0.0)
    statut = db.Column(db.String(20), default='active')  # active, completed
    
    # Compatibility properties for English code
    @property
    def entry_time(self):
        return self.heure_entree
    
    @property
    def exit_time(self):
        return self.heure_sortie
    
    @exit_time.setter
    def exit_time(self, value):
        self.heure_sortie = value
    
    @property
    def fee(self):
        return self.montant
    
    @fee.setter
    def fee(self, value):
        self.montant = value
    
    @property
    def status(self):
        return self.statut
    
    @status.setter
    def status(self, value):
        self.statut = value
    
    # Relationships
    bus = db.relationship('Bus', backref='sessions')
    slot = db.relationship('ParkingSlot', backref='sessions')

class Reservation(db.Model):
    __tablename__ = 'reservations'
    id = db.Column(db.Integer, primary_key=True)
    bus_id = db.Column(db.Integer, db.ForeignKey('buses.id'), nullable=False)
    heure_souhaitee = db.Column(db.DateTime, nullable=False)
    predicted_slot_id = db.Column(db.Integer, db.ForeignKey('parking_slots.id'), nullable=True)
    statut = db.Column(db.String(20), default='pending') # pending, confirmed, cancelled, fulfilled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    bus = db.relationship('Bus', backref='reservation_list')
    slot = db.relationship('ParkingSlot', backref='reservation_list')
