# models/user_model.py
import bcrypt
from database.db import get_conn_cursor

class UserModel:
    @staticmethod
    def authenticate(username, password):
        """Authenticate user credentials"""
        try:
            with get_conn_cursor() as (conn, cur):
                cur.execute(
                    "SELECT id, username, password_hash, role FROM users WHERE username = %s",
                    (username,)
                )
                user = cur.fetchone()

                if not user:
                    return None, "Invalid username"

                if bcrypt.checkpw(password.encode(), user['password_hash'].encode()):
                    return user, None
                return None, "Invalid password"
        except Exception as e:
            return None, f"Database error: {str(e)}"

    @staticmethod
    def get_all_cashiers():
        """Get all cashier users"""
        try:
            with get_conn_cursor() as (conn, cur):
                cur.execute("SELECT id, username FROM users WHERE role='cashier'")
                return cur.fetchall()
        except Exception as e:
            raise Exception(f"Failed to fetch cashiers: {str(e)}")

    @staticmethod
    def create_cashier(username, password):
        """Create a new cashier"""
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        try:
            with get_conn_cursor() as (conn, cur):
                cur.execute(
                    "INSERT INTO users (username, password_hash, role) VALUES (%s, %s, 'cashier')",
                    (username, hashed)
                )
                conn.commit()
                return cur.lastrowid
        except Exception as e:
            raise Exception(f"Failed to create cashier: {str(e)}")

    @staticmethod
    def update_cashier(user_id, username):
        """Update cashier username"""
        try:
            with get_conn_cursor() as (conn, cur):
                cur.execute("UPDATE users SET username=%s WHERE id=%s", (username, user_id))
                conn.commit()
        except Exception as e:
            raise Exception(f"Failed to update cashier: {str(e)}")

    @staticmethod
    def delete_cashier(user_id):
        """Delete a cashier"""
        try:
            with get_conn_cursor() as (conn, cur):
                cur.execute("DELETE FROM users WHERE id=%s", (user_id,))
                conn.commit()
        except Exception as e:
            raise Exception(f"Failed to delete cashier: {str(e)}")