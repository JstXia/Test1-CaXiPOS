# admin_dashboard.py
from PyQt6.QtWidgets import QWidget, QLabel, QHBoxLayout, QVBoxLayout, QFrame
from PyQt6.QtGui import QFont
from database.db import get_conn_cursor
from datetime import datetime, date


class StatTile(QFrame):
    def __init__(self, title, value, subtitle=''):
        super().__init__()
        self.setMinimumHeight(100)
        self.setStyleSheet('border-radius:8px; padding:12px; background: white;')
        layout = QVBoxLayout(self)
        t = QLabel(title)
        t.setStyleSheet('color: #032f4b; font-size: 14px;')
        v = QLabel(str(value))
        v.setFont(QFont('Arial', 24, QFont.Weight.Bold))
        v.setStyleSheet('color: #0b6fa4;')
        layout.addWidget(t)
        layout.addWidget(v)
        if subtitle:
            sub = QLabel(subtitle)
            sub.setStyleSheet('color: #666; font-size: 12px;')
            layout.addWidget(sub)
        layout.addStretch()


class AdminDashboard(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.load_stats()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        title = QLabel('Dashboard')
        title.setFont(QFont('Arial', 18, QFont.Weight.Bold))
        title.setStyleSheet('color: #032f4b; margin-bottom: 20px;')
        layout.addWidget(title)

        self.tiles_layout = QHBoxLayout()
        layout.addLayout(self.tiles_layout)
        layout.addStretch()

    def load_stats(self):
        try:
            with get_conn_cursor() as (conn, cur):
                # Clear existing tiles
                for i in reversed(range(self.tiles_layout.count())):
                    self.tiles_layout.itemAt(i).widget().setParent(None)

                # Total Products
                cur.execute("SELECT COUNT(*) as count FROM inventory")
                total_products = cur.fetchone()['count']

                # Total Sales Today
                today = date.today().isoformat()
                cur.execute("SELECT SUM(total) as total FROM sales WHERE DATE(created_at) = %s", (today,))
                today_sales = cur.fetchone()['total'] or 0

                # Total Transactions Today
                cur.execute("SELECT COUNT(*) as count FROM sales WHERE DATE(created_at) = %s", (today,))
                today_transactions = cur.fetchone()['count']

                # Low Stock Items
                cur.execute("SELECT COUNT(*) as count FROM inventory WHERE quantity < 10")
                low_stock = cur.fetchone()['count']

                # Add tiles
                self.tiles_layout.addWidget(StatTile('Total Products', total_products))
                self.tiles_layout.addWidget(StatTile("Today's Sales", f"${today_sales:.2f}"))
                self.tiles_layout.addWidget(StatTile("Today's Transactions", today_transactions))
                self.tiles_layout.addWidget(StatTile('Low Stock Items', low_stock, '(< 10 units)'))

        except Exception as e:
            print(f"Error loading dashboard stats: {e}")