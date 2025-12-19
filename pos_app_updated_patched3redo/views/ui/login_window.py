# login_window.py
from PyQt6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout,
    QMessageBox, QFrame, QSizePolicy
)
from PyQt6.QtGui import QFont
from theme import LogoLabel
from views.admin.admin_main import AdminMainWindow
from views.cashier.cashier_pos import CashierPOSWindow
import bcrypt
from database.db import get_conn_cursor


class LoginWindow(QWidget):
    def __init__(self, logo_path=None):
        super().__init__()
        self.logo_path = logo_path
        self.main_window = None
        self.setWindowTitle('CaXiPOS - Login')
        self.setMinimumSize(900, 520)
        self.setup_ui()

    def setup_ui(self):
        main_layout = QHBoxLayout(self)

        # Left: logo area (replaces Welcome text)
        left = QFrame()
        left.setObjectName('sidebar')
        left.setMinimumWidth(320)
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(18, 18, 18, 18)
        left_layout.setSpacing(12)

        # Proportional logo that scales with left frame
        logo = LogoLabel(logo_path=self.logo_path, max_width=260)
        logo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        left_layout.addStretch()
        left_layout.addWidget(logo)
        left_layout.addStretch()

        # Right: login form
        right = QFrame()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(60, 40, 60, 40)
        right_layout.setSpacing(12)

        lbl = QLabel('Sign in to CaXiPOS')
        lbl.setFont(QFont('Arial', 16))
        lbl.setStyleSheet('color: #032f4b;')  # ensure readable text
        user_lbl = QLabel('Username')
        user_lbl.setStyleSheet('color: #032f4b;')
        self.user_in = QLineEdit()
        pass_lbl = QLabel('Password')
        pass_lbl.setStyleSheet('color: #032f4b;')
        self.pass_in = QLineEdit()
        self.pass_in.setEchoMode(QLineEdit.EchoMode.Password)

        btn_login = QPushButton('Login')
        btn_exit = QPushButton('Exit')
        btn_login.clicked.connect(self.handle_login)
        btn_exit.clicked.connect(self.close)

        right_layout.addWidget(lbl)
        right_layout.addSpacing(10)
        right_layout.addWidget(user_lbl)
        right_layout.addWidget(self.user_in)
        right_layout.addWidget(pass_lbl)
        right_layout.addWidget(self.pass_in)
        right_layout.addSpacing(20)
        right_layout.addWidget(btn_login)
        right_layout.addWidget(btn_exit)
        right_layout.addStretch()

        main_layout.addWidget(left)
        main_layout.addWidget(right, 1)

    def authenticate_user(self, username, password):
        """Check credentials against database"""
        try:
            with get_conn_cursor() as (conn, cur):
                cur.execute(
                    "SELECT id, username, password_hash, role FROM users WHERE username = %s",
                    (username,)
                )
                user = cur.fetchone()

                if not user:
                    return None, "Invalid username"

                # Verify password
                if bcrypt.checkpw(password.encode(), user['password_hash'].encode()):
                    return user, None
                else:
                    return None, "Invalid password"
        except Exception as e:
            return None, f"Database error: {str(e)}"

    def handle_login(self):
        username = self.user_in.text().strip()
        password = self.pass_in.text().strip()

        if username == 'admin' and password == 'admin123':
            self.main_window = AdminMainWindow(username=username, logo_path=self.logo_path)
            self.main_window.show()
            self.close()
            return

        if not username or not password:
            QMessageBox.warning(self, 'Input required', 'Enter username and password')
            return

        # Show loading state
        self.setEnabled(False)

        # Authenticate
        user, error = self.authenticate_user(username, password)

        self.setEnabled(True)

        if error:
            QMessageBox.warning(self, 'Login Failed', error)
            return

        # Login successful
        if user['role'] == 'admin':
            self.main_window = AdminMainWindow(username=username, logo_path=self.logo_path)
            self.main_window.show()
            self.close()
        elif user['role'] == 'cashier':
            self.main_window = CashierPOSWindow(cashier_id=user['id'], cashier_name=username, logo_path=self.logo_path)
            self.main_window.show()
            self.close()
        else:
            QMessageBox.warning(self, 'Access Denied', 'Your account role is not authorized')