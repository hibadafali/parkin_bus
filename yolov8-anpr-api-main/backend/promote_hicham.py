from app import db, create_app
from app.models.models import User

app = create_app()
with app.app_context():
    # Force Hicham to be admin if you want him to see EVERYTHING
    hicham = User.query.filter_by(email='hicham@busparking.ma').first()
    if hicham:
        hicham.role = 'admin'
        print("Hicham is now Admin")
    
    db.session.commit()
