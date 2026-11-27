import os
import requests

OBJECTS = [
    "raw_customers",
    "raw_sales",
    "stg_customers",
    "stg_sales",
    "dim_customers",
    "fact_sales"
]

SUPERSET_DATASET_TABLES = [
    "dim_customers",
    "fact_sales"
]

class SupersetSyncHelper:
    def __init__(self):
        self.url = os.getenv("SUPERSET_URL", "http://127.0.0.1:9005").rstrip('/')
        self.username = os.getenv("SUPERSET_USERNAME", "admin")
        self.password = os.environ["SUPERSET_PASSWORD"]
        self.token = None
        self.headers = {}
        self.session = requests.Session()

    def login(self):
        login_url = f"{self.url}/api/v1/security/login"
        payload = {
            "username": self.username,
            "password": self.password,
            "provider": "db"
        }
        try:
            print(f"Connecting to Superset at: {login_url}")
            resp = self.session.post(login_url, json=payload, timeout=15)
            resp.raise_for_status()
            self.token = resp.json().get("access_token")
            self.headers = {
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json"
            }
            
            # Fetch CSRF token using the authorization token
            csrf_url = f"{self.url}/api/v1/security/csrf_token/"
            csrf_resp = self.session.get(csrf_url, headers={"Authorization": f"Bearer {self.token}"}, timeout=10)
            csrf_resp.raise_for_status()
            csrf_token = csrf_resp.json().get("result")
            self.headers["X-CSRFToken"] = csrf_token
            
            print("Successfully authenticated and fetched CSRF token from Apache Superset REST API.")
            return True
        except Exception as e:
            print(f"Warning: Could not connect to Superset API. Details: {e}")
            return False

    def get_or_create_database(self):
        db_url = f"{self.url}/api/v1/database/"
        # Search if DuckDB database already exists
        try:
            q_param = '{"filters":[{"col":"database_name","opr":"eq","value":"DuckDB_Analytics"}]}'
            resp = self.session.get(db_url, headers=self.headers, params={"q": q_param}, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            if data.get("count", 0) > 0:
                db_id = data["result"][0]["id"]
                print(f"Database 'DuckDB_Analytics' already exists with ID: {db_id}")
                return db_id
        except Exception as e:
            print(f"Database search failed: {e}. Attempting manual search in full database list.")

        # Full database list search fallback
        try:
            resp = self.session.get(db_url, headers=self.headers, timeout=10)
            resp.raise_for_status()
            for db in resp.json().get("result", []):
                if db.get("database_name") == "DuckDB_Analytics":
                    db_id = db.get("id")
                    print(f"Found 'DuckDB_Analytics' with ID {db_id} in full list.")
                    return db_id
        except Exception as e:
            print(f"Database list failed: {e}")

        # If it doesn't exist, create it
        print("Creating connection to DuckDB database in Superset...")
        create_payload = {
            "database_name": "DuckDB_Analytics",
            "sqlalchemy_uri": "duckdb:////app/duckdb/equipo_analytics.duckdb",
            "configuration_method": "sqlalchemy_form",
            "expose_in_sqllab": True
        }
        try:
            resp = self.session.post(db_url, headers=self.headers, json=create_payload, timeout=10)
            if resp.status_code not in (200, 201):
                print(f"Error status code: {resp.status_code}, detail: {resp.text}")
            resp.raise_for_status()
            db_id = resp.json().get("id")
            print(f"Successfully connected DuckDB in Superset (ID: {db_id}).")
            return db_id
        except Exception as e:
            print(f"Failed to create database connection in Superset: {e}")
            return None

    def register_dataset(self, db_id, table_name):
        dataset_url = f"{self.url}/api/v1/dataset/"
        # Check if already registered
        try:
            q_param = f'{{"filters":[{{"col":"table_name","opr":"eq","value":"{table_name}"}}]}}'
            resp = self.session.get(dataset_url, headers=self.headers, params={"q": q_param}, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            if data.get("count", 0) > 0:
                print(f"Dataset for table '{table_name}' already exists in Superset.")
                return True
        except Exception as e:
            print(f"Dataset search failed: {e}")

        # Register dataset
        print(f"Registering table '{table_name}' as dataset in Superset...")
        payload = {
            "database": db_id,
            "table_name": table_name,
            "schema": "main"
        }
        try:
            resp = self.session.post(dataset_url, headers=self.headers, json=payload, timeout=10)
            if resp.status_code not in (200, 201):
                print(f"Error status code: {resp.status_code}, detail: {resp.text}")
            resp.raise_for_status()
            print(f"Dataset '{table_name}' registered successfully.")
            return True
        except Exception as e:
            if "already exists" in str(e).lower():
                print(f"Dataset '{table_name}' already exists.")
                return True
            print(f"Failed to register dataset for '{table_name}': {e}")
            return False

def sync_with_superset():
    print("Initiating automatic Superset sync...")
    helper = SupersetSyncHelper()
    if not helper.login():
        print("Skipping Superset sync: Could not authenticate (is Superset running?).")
        return False

    db_id = helper.get_or_create_database()
    if not db_id:
        print("Skipping Superset sync: Failed to establish DuckDB database connection.")
        return False

    success = True
    for table in SUPERSET_DATASET_TABLES:
        if not helper.register_dataset(db_id, table):
            success = False

    if success:
        print("Superset sync completed successfully.")
    else:
        print("Superset sync finished with some warnings.")
    return success

if __name__ == "__main__":
    sync_with_superset()
