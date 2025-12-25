from app import create_app, db
from app.models.models import Bus

app = create_app()

buses_data = [
    ('45678-A-12', 'CTM Transport', 'Mercedes Sprinter'),
    ('23456-B-34', 'Supratours', 'Volvo 9700'),
    ('67890-C-56', 'ALSA', 'Scania Touring'),
    ('12345-D-78', 'CTM Transport', 'Irisbus Crossway'),
    ('89012-E-90', 'Supratours', 'MAN Lion Coach'),
    ('34567-F-23', 'ONCF Supratours', 'Mercedes Tourismo'),
    ('56789-G-45', 'CTM Transport', 'Volvo 9700'),
    ('78901-H-67', 'ALSA', 'Setra S515'),
    ('90123-I-89', 'Nejme Chamal', 'Irisbus Evadys'),
    ('11223-J-01', 'CTM Transport', 'Scania Interlink'),
    ('33445-K-23', 'Supratours', 'Mercedes Sprinter'),
    ('55667-L-45', 'ALSA', 'Volvo 9900'),
    ('77889-M-67', 'Ghazala Transport', 'MAN Lion Coach'),
    ('99001-N-89', 'CTM Transport', 'Setra S516'),
    ('22334-O-12', 'Supratours', 'Irisbus Crossway'),
    ('44556-P-34', 'ONCF Supratours', 'Mercedes Tourismo'),
    ('66778-Q-56', 'ALSA', 'Volvo 9700'),
    ('88990-R-78', 'Nejme Chamal', 'Scania Touring'),
    ('10112-S-90', 'CTM Transport', 'MAN Lion Coach'),
    ('32334-T-23', 'Ghazala Transport', 'Mercedes Sprinter')
]

with app.app_context():
    # Check if buses already exist
    if Bus.query.count() == 0:
        for plaque, compagnie, type_bus in buses_data:
            bus = Bus(
                plaque_immatriculation=plaque,
                compagnie=compagnie,
                type_bus=type_bus
            )
            db.session.add(bus)
        db.session.commit()
        print(f"✅ {len(buses_data)} bus ont été insérés avec succès dans SQLite.")
    else:
        print(f"ℹ️ La table des bus contient déjà {Bus.query.count()} entrées.")
