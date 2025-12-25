import pymysql

conn = pymysql.connect(host='localhost', user='root', password='', database='bus_parking')
cursor = conn.cursor()

def check_table(name):
    print(f"\n--- Structure de la table: {name} ---")
    try:
        cursor.execute(f"DESCRIBE {name}")
        for row in cursor.fetchall():
            print(row)
    except Exception as e:
        print(f"Erreur: {e}")

check_table('users')
check_table('buses')
check_table('parkings')
check_table('parking_slots')
check_table('parking_sessions')

conn.close()
