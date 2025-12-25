from app import db, create_app
from app.models.models import Reservation

app = create_app()
with app.app_context():
    db.create_all()
    print("✅ Base de données mise à jour avec la table reservations !")
