import sqlite3

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "aegis.db"


def get_connection():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():

    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS devices (
                mac TEXT PRIMARY KEY,
                ip TEXT NOT NULL,
                hostname TEXT,
                vendor TEXT,
                first_seen TEXT NOT NULL,
                last_seen TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'offline'
            )
        """)

        connection.commit()


def get_device(mac):

    with get_connection() as connection:
        return connection.execute(
            "SELECT * FROM devices WHERE mac = ?",
            (mac,)
        ).fetchone()


def mark_all_offline():

    with get_connection() as connection:
        connection.execute("""
            UPDATE devices
            SET status = 'offline'
        """)
        connection.commit()


def save_device(device, timestamp):

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO devices (
                mac, ip, hostname, vendor,
                first_seen, last_seen, status
            )
            VALUES (?, ?, ?, ?, ?, ?, 'online')

            ON CONFLICT(mac) DO UPDATE SET
                ip = excluded.ip,
                hostname = COALESCE(
                    excluded.hostname, devices.hostname
                ),
                vendor = COALESCE(
                    excluded.vendor, devices.vendor
                ),
                last_seen = excluded.last_seen,
                status = 'online'
        """, (
            device.mac,
            device.ip,
            device.hostname,
            device.vendor,
            timestamp,
            timestamp,
        ))

        connection.commit()


def get_all_devices():

    with get_connection() as connection:
        return connection.execute("""
            SELECT * FROM devices
            ORDER BY ip
        """).fetchall()
