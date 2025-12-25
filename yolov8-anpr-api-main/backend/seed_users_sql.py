"""
Alternative seed script using direct SQL approach to avoid circular imports.
"""
import pymysql
from werkzeug.security import generate_password_hash

# Database connection
conn = pymysql.connect(
    host='localhost',
    user='root',
    password='',
    database='bus_parking'
)

cursor = conn.cursor()

print("Creating seed users...")

# Admin user
admin_password = generate_password_hash('admin123')
try:
    cursor.execute("""
        INSERT INTO users (username, email, password_hash, role, created_at)
        VALUES (%s, %s, %s, %s, NOW())
    """, ('admin', 'admin@busparking.com', admin_password, 'admin'))
    print("✓ Created admin user (username: admin, password: admin123)")
except pymysql.err.IntegrityError:
    print("✓ Admin user already exists")

# Driver user
driver_password = generate_password_hash('driver123')
try:
    cursor.execute("""
        INSERT INTO users (username, email, password_hash, role, created_at)
        VALUES (%s, %s, %s, %s, NOW())
    """, ('driver1', 'driver1@busparking.com', driver_password, 'driver'))
    print("✓ Created driver user (username: driver1, password: driver123)")
except pymysql.err.IntegrityError:
    print("✓ Driver user already exists")

# Operator user
operator_password = generate_password_hash('operator123')
try:
    cursor.execute("""
        INSERT INTO users (username, email, password_hash, role, created_at)
        VALUES (%s, %s, %s, %s, NOW())
    """, ('operator1', 'operator1@busparking.com', operator_password, 'operator'))
    print("✓ Created operator user (username: operator1, password: operator123)")
except pymysql.err.IntegrityError:
    print("✓ Operator user already exists")

conn.commit()
cursor.close()
conn.close()

print("\n✅ Seed users created successfully!")
print("\nTest credentials:")
print("  Admin    - username: admin, password: admin123")
print("  Driver   - username: driver1, password: driver123")
print("  Operator - username: operator1, password: operator123")
