# models/product_model.py
from database.db import get_conn_cursor

class ProductModel:
    @staticmethod
    def get_all():
        """Get all products"""
        try:
            with get_conn_cursor() as (conn, cur):
                cur.execute("SELECT id, sku, name, price, quantity FROM inventory ORDER BY name")
                return cur.fetchall()
        except Exception as e:
            raise Exception(f"Failed to fetch products: {str(e)}")

    @staticmethod
    def get_by_id(product_id):
        """Get product by ID"""
        try:
            with get_conn_cursor() as (conn, cur):
                cur.execute("SELECT * FROM inventory WHERE id = %s", (product_id,))
                return cur.fetchone()
        except Exception as e:
            raise Exception(f"Failed to fetch product: {str(e)}")

    @staticmethod
    def create(sku, name, price, stock):
        """Create new product"""
        try:
            with get_conn_cursor() as (conn, cur):
                cur.execute(
                    """INSERT INTO inventory (sku, name, price, quantity) 
                       VALUES (%s, %s, %s, %s)""",
                    (sku, name, price, stock)
                )
                conn.commit()
                return cur.lastrowid
        except Exception as e:
            raise Exception(f"Failed to create product: {str(e)}")

    @staticmethod
    def update(product_id, sku, name, price, stock):
        """Update product"""
        try:
            with get_conn_cursor() as (conn, cur):
                cur.execute(
                    """UPDATE inventory 
                       SET sku = %s, name = %s, price = %s, quantity = %s 
                       WHERE id = %s""",
                    (sku, name, price, stock, product_id)
                )
                conn.commit()
        except Exception as e:
            raise Exception(f"Failed to update product: {str(e)}")

    @staticmethod
    def delete(product_id):
        """Delete product"""
        try:
            with get_conn_cursor() as (conn, cur):
                cur.execute("DELETE FROM inventory WHERE id = %s", (product_id,))
                conn.commit()
        except Exception as e:
            raise Exception(f"Failed to delete product: {str(e)}")

    @staticmethod
    def restock(product_id, amount):
        """Add stock to product"""
        try:
            with get_conn_cursor() as (conn, cur):
                cur.execute(
                    "UPDATE inventory SET quantity = quantity + %s WHERE id = %s",
                    (amount, product_id)
                )
                conn.commit()
        except Exception as e:
            raise Exception(f"Failed to restock product: {str(e)}")