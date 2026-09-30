import urllib.parse
from sqlalchemy import create_engine, text

# Test 1: URL as is from .env with pg8000 driver
url_with_pg8000_encoded = "postgresql+pg8000://postgres:Pm073%402290@localhost:5432/Shopify%20Liquid%20Generator"
try:
    print("Test 1: Trying url with encoded database name...")
    engine = create_engine(url_with_pg8000_encoded)
    with engine.connect() as conn:
        print("Success!")
except Exception as e:
    print(f"Failed: {e}")

# Test 2: URL with unquoted/decoded path name
# We decode the database name part or the whole URL?
# If we decode the database name:
parsed = urllib.parse.urlsplit(url_with_pg8000_encoded)
decoded_database = urllib.parse.unquote(parsed.path[1:])
# Reconstruct URL
reconstructed = f"{parsed.scheme}://{parsed.netloc}/{decoded_database}"
print(f"Reconstructed URL: {reconstructed}")
try:
    print("Test 2: Trying reconstructed url with decoded database name...")
    engine = create_engine(reconstructed)
    with engine.connect() as conn:
        print("Success!")
except Exception as e:
    print(f"Failed: {e}")
