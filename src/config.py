"""Configuration from environment variables (see .env.example)."""
import os

API_BASE_URL = os.getenv("API_BASE_URL", "https://jsonplaceholder.typicode.com")

MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
    "database": os.getenv("MYSQL_DATABASE", "api_data"),
}
