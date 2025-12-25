from app import db, create_app
from sqlalchemy import text

app = create_app()
with app.app_context():
    try:
        db.session.execute(text('ALTER TABLE parking_slots ADD COLUMN latitude FLOAT'))
        db.session.execute(text('ALTER TABLE parking_slots ADD COLUMN longitude FLOAT'))
        db.session.commit()
        print("✅ Colonnes latitude/longitude ajoutées !")
    except Exception as e:
        print(f"Note: {e}")
