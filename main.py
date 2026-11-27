"""REST API Data Fetcher and Processor.

Fetches structured JSON from a public REST API, parses and filters the
records, and bulk-ingests them into normalised database tables.

Usage:
    python main.py                 # SQLite demo database (data.db)
    python main.py --db mysql      # MySQL (configure via .env / env vars)
"""
import argparse

from src.config import API_BASE_URL, MYSQL_CONFIG
from src.fetcher import fetch_json
from src.parser import parse_posts, parse_users
from src.storage import MySQLStorage, SQLiteStorage


def main():
    arg_parser = argparse.ArgumentParser(description=__doc__)
    arg_parser.add_argument(
        "--db",
        choices=["sqlite", "mysql"],
        default="sqlite",
        help="storage backend (default: sqlite)",
    )
    args = arg_parser.parse_args()

    print(f"Fetching users and posts from {API_BASE_URL} ...")
    raw_users = fetch_json(f"{API_BASE_URL}/users")
    raw_posts = fetch_json(f"{API_BASE_URL}/posts")

    users = parse_users(raw_users)
    posts = parse_posts(raw_posts, valid_user_ids={u["id"] for u in users})
    print(
        f"Parsed {len(users)} valid users and {len(posts)} valid posts "
        f"(from {len(raw_users)} / {len(raw_posts)} raw records)."
    )

    if args.db == "mysql":
        storage = MySQLStorage(MYSQL_CONFIG)
    else:
        storage = SQLiteStorage("data.db")

    try:
        storage.create_tables()
        stored_users = storage.insert_users(users)
        stored_posts = storage.insert_posts(posts)
    finally:
        storage.close()

    print(f"Stored {stored_users} users and {stored_posts} posts.")


if __name__ == "__main__":
    main()
