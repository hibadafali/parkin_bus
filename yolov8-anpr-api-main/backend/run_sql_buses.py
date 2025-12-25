from app import db, create_app
from sqlalchemy import text

app = create_app()
with app.app_context():
    with open('insert_moroccan_buses.sql', 'r', encoding='utf-8') as f:
        sql = f.read()
        for statement in sql.split(';'):
            if statement.strip():
                try:
                    db.session.execute(text(statement))
                    print(f"Executed: {statement[:50]}...")
                except Exception as e:
                    print(f"Note: {e}")
    db.session.commit()
    print("✅ Bus marocains insérés !")
