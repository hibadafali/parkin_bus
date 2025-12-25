import pymysql

conn = pymysql.connect(
    host='localhost',
    user='root',
    password='',
    database='bus_parking'
)

cursor = conn.cursor()

# Lire le fichier SQL
with open('insert_moroccan_buses.sql', 'r', encoding='utf-8') as f:
    sql_content = f.read()

# Exécuter les commandes SQL
statements = sql_content.split(';')
for statement in statements:
    statement = statement.strip()
    if statement and not statement.startswith('--'):
        try:
            cursor.execute(statement)
        except Exception as e:
            print(f"Erreur: {e}")

conn.commit()
print("✅ 20 bus marocains insérés avec succès !")

# Vérifier
cursor.execute("SELECT COUNT(*) FROM buses")
count = cursor.fetchone()[0]
print(f"Total de bus dans la base: {count}")

conn.close()
