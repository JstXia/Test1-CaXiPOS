# logic/database_products.py
from database.db import get_conn_cursor

def get_all_products():
    with get_conn_cursor() as (conn, cur):
        cur.execute("SELECT id, sku, name, price, quantity as stock FROM inventory ORDER BY name ASC")
        return cur.fetchall()

def add_product(sku, name, price, stock, category=None):
    with get_conn_cursor() as (conn, cur):
        cur.execute(
            """INSERT INTO inventory (sku, name, price, quantity, category) 
               VALUES (%s, %s, %s, %s, %s)""",
            (sku, name, price, stock, category)
        )
        conn.commit()
        return cur.lastrowid

def update_product(pid, sku, name, price, stock, category=None):
    with get_conn_cursor() as (conn, cur):
        cur.execute(
            """UPDATE inventory 
               SET sku=%s, name=%s, price=%s, quantity=%s, category=%s 
               WHERE id=%s""",
            (sku, name, price, stock, category, pid)
        )
        conn.commit()

def delete_product(pid):
    with get_conn_cursor() as (conn, cur):
        cur.execute("DELETE FROM inventory WHERE id=%s", (pid,))
        conn.commit()

def restock_product(pid, add_amount):
    with get_conn_cursor() as (conn, cur):
        cur.execute("UPDATE inventory SET quantity = quantity + %s WHERE id = %s", (add_amount, pid))
        conn.commit()