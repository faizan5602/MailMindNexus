"""MySQL-backed local inbox cache."""

import os
import time

from mailmindnexus.services.network_activity import record_activity


def is_configured():
    return bool(os.environ.get("MYSQL_PASSWORD"))


def _connect():
    try:
        import mysql.connector
    except ImportError as error:
        raise RuntimeError(
            "MySQL connector is missing. Install requirements.txt."
        ) from error
    if not is_configured():
        raise RuntimeError(
            "MySQL is not configured. Set MYSQL_PASSWORD and MYSQL_DATABASE."
        )
    return mysql.connector.connect(
        host=os.environ.get("MYSQL_HOST", "127.0.0.1"),
        port=int(os.environ.get("MYSQL_PORT", "3306")),
        user=os.environ.get("MYSQL_USER", "mailmind"),
        password=os.environ["MYSQL_PASSWORD"],
        database=os.environ.get("MYSQL_DATABASE", "email_sender"),
        connection_timeout=5,
    )


def _ensure_table(cursor):
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS mail_cache (
            account_email VARCHAR(320) NOT NULL,
            message_id VARCHAR(255) NOT NULL,
            sender VARCHAR(512) NOT NULL,
            subject TEXT NOT NULL,
            body MEDIUMTEXT NOT NULL,
            received_at VARCHAR(255) NOT NULL,
            cached_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                ON UPDATE CURRENT_TIMESTAMP,
            PRIMARY KEY (account_email, message_id)
        ) CHARACTER SET utf8mb4
        """
    )


def cache_emails(account_email, emails):
    """Persist fetched Gmail messages to the configured local MySQL database."""
    started = time.monotonic()
    connection = None
    try:
        connection = _connect()
        cursor = connection.cursor()
        _ensure_table(cursor)
        cursor.executemany(
            """
            INSERT INTO mail_cache
                (account_email, message_id, sender, subject, body, received_at)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE sender=VALUES(sender),
                subject=VALUES(subject), body=VALUES(body),
                received_at=VALUES(received_at)
            """,
            [
                (
                    account_email,
                    item["id"],
                    item["sender"],
                    item["subject"],
                    item["body"],
                    item.get("date", ""),
                )
                for item in emails
            ],
        )
        connection.commit()
        cursor.close()
        record_activity(
            "MySQL inbox cache",
            "Success",
            f"Stored {len(emails)} message(s) in {os.environ.get('MYSQL_DATABASE', 'email_sender')}",
            time.monotonic() - started,
        )
    except Exception as error:
        record_activity(
            "MySQL inbox cache",
            "Error",
            f"{type(error).__name__}: {error}",
            time.monotonic() - started,
        )
        raise
    finally:
        if connection is not None:
            connection.close()


def get_cached_emails(account_email, limit=50):
    """Read the most recently cached messages for an account."""
    started = time.monotonic()
    connection = None
    try:
        connection = _connect()
        cursor = connection.cursor(dictionary=True)
        _ensure_table(cursor)
        cursor.execute(
            """
            SELECT message_id AS id, sender, subject, body, received_at AS date
            FROM mail_cache
            WHERE account_email = %s
            ORDER BY cached_at DESC
            LIMIT %s
            """,
            (account_email, limit),
        )
        emails = cursor.fetchall()
        cursor.close()
        record_activity(
            "MySQL inbox cache",
            "Success",
            f"Loaded {len(emails)} cached message(s)",
            time.monotonic() - started,
        )
        return emails
    except Exception as error:
        record_activity(
            "MySQL inbox cache",
            "Error",
            f"{type(error).__name__}: {error}",
            time.monotonic() - started,
        )
        raise
    finally:
        if connection is not None:
            connection.close()


def check_connection():
    started = time.monotonic()
    connection = None
    try:
        connection = _connect()
        cursor = connection.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()[0]
        cursor.close()
        record_activity(
            "MySQL connection",
            "Success",
            f"MySQL server version {version}",
            time.monotonic() - started,
        )
        return version
    except Exception as error:
        record_activity(
            "MySQL connection",
            "Error",
            f"{type(error).__name__}: {error}",
            time.monotonic() - started,
        )
        raise
    finally:
        if connection is not None:
            connection.close()
