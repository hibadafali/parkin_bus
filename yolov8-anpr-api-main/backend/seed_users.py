"""
Seed script to create initial admin and driver users.
Run this after init_db.py to create test accounts.
"""
from app import create_app, db
from app.models.models import User

app = create_app()

with app.app_context():
    print("Creating seed users...")
    
    # Check if admin exists
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@busparking.com',
            role='admin'
        )
        admin.set_password('admin123')  # Change this in production!
        db.session.add(admin)
        print("✓ Created admin user (username: admin, password: admin123)")
    else:
        print("✓ Admin user already exists")
    
    # Check if driver exists
    driver = User.query.filter_by(username='driver1').first()
    if not driver:
        driver = User(
            username='driver1',
            email='driver1@busparking.com',
            role='driver'
        )
        driver.set_password('driver123')  # Change this in production!
        db.session.add(driver)
        print("✓ Created driver user (username: driver1, password: driver123)")
    else:
        print("✓ Driver user already exists")
    
    # Create operator user
    operator = User.query.filter_by(username='operator1').first()
    if not operator:
        operator = User(
            username='operator1',
            email='operator1@busparking.com',
            role='operator'
        )
        operator.set_password('operator123')
        db.session.add(operator)
        print("✓ Created operator user (username: operator1, password: operator123)")
    else:
        print("✓ Operator user already exists")
    
    db.session.commit()
    print("\n✅ Seed users created successfully!")
    print("\nTest credentials:")
    print("  Admin    - username: admin, password: admin123")
    print("  Driver   - username: driver1, password: driver123")
    print("  Operator - username: operator1, password: operator123")
