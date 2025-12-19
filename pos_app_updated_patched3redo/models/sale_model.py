# models/sale_model.py
from decimal import Decimal
from database.db import get_conn_cursor


class SaleModel:
    @staticmethod
    def create_sale(total, cashier_name, items):
        """Create a new sale with items"""
        try:
            with get_conn_cursor() as (conn, cur):
                # Create sale record
                cur.execute(
                    """INSERT INTO sales (total, cashier) 
                       VALUES (%s, %s)""",
                    (total, cashier_name)
                )
                sale_id = cur.lastrowid

                # Add sale items and update inventory
                for item in items:
                    cur.execute(
                        """INSERT INTO sale_items (sale_id, inventory_id, qty, unit_price) 
                           VALUES (%s, %s, %s, %s)""",
                        (sale_id, item['pid'], item['qty'], item['price'])
                    )
                    cur.execute(
                        "UPDATE inventory SET quantity = quantity - %s WHERE id = %s",
                        (item['qty'], item['pid'])
                    )

                conn.commit()
                return sale_id
        except Exception as e:
            raise Exception(f"Failed to create sale: {str(e)}")

    @staticmethod
    def get_sales_by_date(date):
        """Get sales for a specific date"""
        try:
            with get_conn_cursor() as (conn, cur):
                cur.execute("""
                    SELECT s.* 
                    FROM sales s 
                    WHERE DATE(s.created_at) = %s 
                    ORDER BY s.created_at DESC
                """, (date,))
                return cur.fetchall()
        except Exception as e:
            raise Exception(f"Failed to fetch sales: {str(e)}")

    @staticmethod
    def get_dashboard_stats():
        """Get dashboard statistics"""
        try:
            with get_conn_cursor() as (conn, cur):
                from datetime import date

                today = date.today().isoformat()

                cur.execute("SELECT COUNT(*) as count FROM inventory")
                total_products = cur.fetchone()['count']

                cur.execute("SELECT SUM(total) as total FROM sales WHERE DATE(created_at) = %s", (today,))
                today_sales = cur.fetchone()['total'] or 0

                cur.execute("SELECT COUNT(*) as count FROM sales WHERE DATE(created_at) = %s", (today,))
                today_transactions = cur.fetchone()['count']

                cur.execute("SELECT COUNT(*) as count FROM inventory WHERE quantity < 10")
                low_stock = cur.fetchone()['count']

                return {
                    'total_products': total_products,
                    'today_sales': today_sales,
                    'today_transactions': today_transactions,
                    'low_stock': low_stock
                }
        except Exception as e:
            raise Exception(f"Failed to fetch dashboard stats: {str(e)}")