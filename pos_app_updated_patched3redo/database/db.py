# database/db.py
import mysql.connector
from contextlib import contextmanager

@contextmanager
def get_conn_cursor():
    """Context manager for database connection"""
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='',  # Your MySQL password here
        database='caxipos',
        autocommit=False
    )
    cur = conn.cursor(dictionary=True)  # Returns rows as dictionaries
    try:
        yield conn, cur
    finally:
        cur.close()
        conn.close()