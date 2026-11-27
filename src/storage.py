"""Storage layer: bulk-ingests parsed records into normalised tables.

Two backends share the same interface:
- MySQLStorage  — the production target from the project description.
- SQLiteStorage — zero-setup fallback so the pipeline runs anywhere.
"""
import sqlite3

MYSQL_SCHEMA = [
    """
    CREATE TABLE IF NOT EXISTS users (
        id INT PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        username VARCHAR(100),
        email VARCHAR(255) NOT NULL,
        city VARCHAR(100),
        company_name VARCHAR(255)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS posts (
        id INT PRIMARY KEY,
        user_id INT NOT NULL,
        title VARCHAR(500) NOT NULL,
        body TEXT,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )
    """,
]

SQLITE_SCHEMA = [
    s.replace("INT PRIMARY KEY", "INTEGER PRIMARY KEY")
     .replace("VARCHAR(255)", "TEXT").replace("VARCHAR(100)", "TEXT")
     .replace("VARCHAR(500)", "TEXT")
    for s in MYSQL_SCHEMA
]


class MySQLStorage:
    def __init__(self, config):
        import mysql.connector  # imported lazily; only needed for MySQL

        self.conn = mysql.connector.connect(
            host=config["host"],
            port=config["port"],
            user=config["user"],
            password=config["password"],
            database=config["database"],
        )

    def create_tables(self):
        cur = self.conn.cursor()
        for stmt in MYSQL_SCHEMA:
            cur.execute(stmt)
        self.conn.commit()
        cur.close()

    def insert_users(self, users):
        sql = (
            "INSERT INTO users (id, name, username, email, city, company_name) "
            "VALUES (%s, %s, %s, %s, %s, %s) "
            "ON DUPLICATE KEY UPDATE name=VALUES(name), username=VALUES(username), "
            "email=VALUES(email), city=VALUES(city), company_name=VALUES(company_name)"
        )
        rows = [
            (u["id"], u["name"], u["username"], u["email"], u["city"], u["company_name"])
            for u in users
        ]
        cur = self.conn.cursor()
        cur.executemany(sql, rows)  # one bulk call for the whole batch
        self.conn.commit()
        cur.close()
        return len(rows)

    def insert_posts(self, posts):
        sql = (
            "INSERT INTO posts (id, user_id, title, body) VALUES (%s, %s, %s, %s) "
            "ON DUPLICATE KEY UPDATE user_id=VALUES(user_id), title=VALUES(title), body=VALUES(body)"
        )
        rows = [(p["id"], p["user_id"], p["title"], p["body"]) for p in posts]
        cur = self.conn.cursor()
        cur.executemany(sql, rows)
        self.conn.commit()
        cur.close()
        return len(rows)

    def close(self):
        self.conn.close()


class SQLiteStorage:
    def __init__(self, path="data.db"):
        self.conn = sqlite3.connect(path)

    def create_tables(self):
        cur = self.conn.cursor()
        for stmt in SQLITE_SCHEMA:
            cur.execute(stmt)
        self.conn.commit()

    def insert_users(self, users):
        rows = [
            (u["id"], u["name"], u["username"], u["email"], u["city"], u["company_name"])
            for u in users
        ]
        self.conn.executemany(
            "INSERT OR REPLACE INTO users (id, name, username, email, city, company_name) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            rows,
        )
        self.conn.commit()
        return len(rows)

    def insert_posts(self, posts):
        rows = [(p["id"], p["user_id"], p["title"], p["body"]) for p in posts]
        self.conn.executemany(
            "INSERT OR REPLACE INTO posts (id, user_id, title, body) VALUES (?, ?, ?, ?)",
            rows,
        )
        self.conn.commit()
        return len(rows)

    def close(self):
        self.conn.close()
