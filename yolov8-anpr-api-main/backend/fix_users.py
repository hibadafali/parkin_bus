from app import db, create_app
from app.models.models import User
from werkzeug.security import generate_password_hash

app = create_app()
with app.app_context():
    # Liste des utilisateurs à créer/mettre à jour
    users_to_add = [
        {
            "nom": "Admin",
            "prenom": "Système",
            "email": "admin@busparking.ma",
            "password": "admin123",
            "role": "admin"
        },
        {
            "nom": "EL ALAMI",
            "prenom": "Hicham",
            "email": "hicham@busparking.ma",
            "password": "operator123",
            "role": "operator"
        },
        {
            "nom": "Chauffeur",
            "prenom": "Bus",
            "email": "driver@busparking.ma",
            "password": "driver123",
            "role": "driver"
        }
    ]

    for u_data in users_to_add:
        user = User.query.filter_by(email=u_data["email"]).first()
        if user:
            # Mettre à jour le mot de passe s'il existe déjà
            user.mot_de_passe = generate_password_hash(u_data["password"])
            print(f"🔄 Mot de passe mis à jour pour : {u_data['email']}")
        else:
            # Créer un nouvel utilisateur
            new_user = User(
                nom=u_data["nom"],
                prenom=u_data["prenom"],
                email=u_data["email"],
                mot_de_passe=generate_password_hash(u_data["password"]),
                role=u_data["role"]
            )
            db.session.add(new_user)
            print(f"✅ Utilisateur créé : {u_data['email']}")
    
    db.session.commit()
    print("\n🚀 Tous les identifiants sont maintenant valides et prêts à l'emploi !")
