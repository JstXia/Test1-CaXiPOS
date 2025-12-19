# admin_cashiers.py
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QListWidget, QPushButton,
    QHBoxLayout, QInputDialog, QMessageBox
)
import bcrypt
from database.db import get_conn_cursor  # ADD THIS

class AdminCashiers(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.refresh()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        title = QLabel('Manage Cashiers')
        layout.addWidget(title)

        self.listw = QListWidget()
        layout.addWidget(self.listw)

        btn_layout = QHBoxLayout()
        btn_add = QPushButton('Add Cashier')
        btn_edit = QPushButton('Edit Selected')
        btn_delete = QPushButton('Delete Selected')

        btn_add.clicked.connect(self.add_cashier)
        btn_edit.clicked.connect(self.edit_cashier)
        btn_delete.clicked.connect(self.delete_cashier)

        btn_layout.addWidget(btn_add)
        btn_layout.addWidget(btn_edit)
        btn_layout.addWidget(btn_delete)
        layout.addLayout(btn_layout)

    def refresh(self):
        try:
            with get_conn_cursor() as (conn, cur):
                cur.execute("SELECT id, username FROM users WHERE role='cashier'")
                rows = cur.fetchall()
                self.cashiers = [{'id': r['id'], 'username': r['username']} for r in rows]
                self.listw.clear()
                for cashier in self.cashiers:
                    self.listw.addItem(f"{cashier['id']}: {cashier['username']}")
        except Exception as e:
            QMessageBox.warning(self, 'DB Error', str(e))

    def add_cashier(self):
        name, ok = QInputDialog.getText(self, 'Add', 'Cashier username:')
        if not ok or not name:
            return

        pwd, ok2 = QInputDialog.getText(self, 'Password', 'Password for cashier:')
        if not ok2 or not pwd:
            return

        hashed = bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()

        try:
            with get_conn_cursor() as (conn, cur):
                cur.execute(
                    "INSERT INTO users (username, password_hash, role) VALUES (%s, %s, 'cashier')",
                    (name, hashed)
                )
                conn.commit()
                self.refresh()
                QMessageBox.information(self, 'Success', 'Cashier added successfully')
        except Exception as e:
            QMessageBox.warning(self, 'Error', str(e))

    def edit_cashier(self):
        r = self.listw.currentRow()
        if r < 0:
            return

        old = self.cashiers[r]
        name, ok = QInputDialog.getText(self, 'Edit', 'Username:', text=old['username'])
        if not ok or not name:
            return

        try:
            with get_conn_cursor() as (conn, cur):
                cur.execute("UPDATE users SET username=%s WHERE id=%s", (name, old['id']))
                conn.commit()
                self.refresh()
                QMessageBox.information(self, 'Success', 'Cashier updated')
        except Exception as e:
            QMessageBox.warning(self, 'Error', str(e))

    def delete_cashier(self):
        r = self.listw.currentRow()
        if r < 0:
            return

        confirm = QMessageBox.question(self, 'Delete', 'Delete selected cashier?')
        if confirm == QMessageBox.StandardButton.Yes:
            try:
                with get_conn_cursor() as (conn, cur):
                    cur.execute("DELETE FROM users WHERE id=%s", (self.cashiers[r]['id'],))
                    conn.commit()
                    self.refresh()
                    QMessageBox.information(self, 'Success', 'Cashier deleted')
            except Exception as e:
                QMessageBox.warning(self, 'Error', str(e))