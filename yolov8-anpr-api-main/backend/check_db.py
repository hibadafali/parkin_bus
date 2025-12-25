import pymysql
import json

try:
    conn = pymysql.connect(
        host='localhost',
        user='root',
        password='',
        database='bus_parking'
    )
    cursor = conn.cursor()
    
    print("Columns in 'parkings' table:")
    cursor.execute("DESCRIBE parkings")
    for row in cursor.fetchall():
        print(row)
        
    print("\nColumns in 'buses' table:")
    cursor.execute("DESCRIBE buses")
    for row in cursor.fetchall():
        print(row)
        
    conn.close()
except Exception as e:
    print(f"Error: {e}")
