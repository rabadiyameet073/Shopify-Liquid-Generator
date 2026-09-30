import pg8000
import urllib.parse

# Default postgres DB url
user = "postgres"
password = urllib.parse.unquote("Pm073%402290")
host = "localhost"
port = 5432

try:
    conn = pg8000.connect(user=user, password=password, host=host, port=port, database="postgres")
    cursor = conn.cursor()
    cursor.execute("SELECT datname FROM pg_database")
    databases = [row[0] for row in cursor.fetchall()]
    print("Existing databases:")
    for db in databases:
        print(f"  - {db}")
    conn.close()
except Exception as e:
    print(f"Connection failed: {e}")
