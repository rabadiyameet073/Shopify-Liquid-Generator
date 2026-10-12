import pg8000
import urllib.parse

user = "postgres"
password = urllib.parse.unquote("Pm073%402290")
host = "localhost"
port = 5432
dbname = "Shopify Liquid Generator"

try:
    conn = pg8000.connect(user=user, password=password, host=host, port=port, database=dbname)
    cursor = conn.cursor()
    cursor.execute("SELECT job_id, status, description, created_at FROM jobs ORDER BY created_at DESC LIMIT 10")
    print("Recent jobs:")
    for row in cursor.fetchall():
        print(f"ID: {row[0]} | Status: {row[1]} | Title: {row[2]} | Date: {row[3]}")
    conn.close()
except Exception as e:
    print(f"Error querying database: {e}")
