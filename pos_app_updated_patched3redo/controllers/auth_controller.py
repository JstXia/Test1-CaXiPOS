# controllers/auth_controller.py
from PyQt6.QtWidgets import QMessageBox
from models.user import UserModel


class AuthController:
    def __init__(self, login_view):
        self.login_view = login_view
        self.current_user = None

    def authenticate(self, username, password):
        """Handle authentication"""
        if not username or not password:
            QMessageBox.warning(self.login_view, 'Input required', 'Enter username and password')
            return False

        user, error = UserModel.authenticate(username, password)

        if error:
            QMessageBox.warning(self.login_view, 'Login Failed', error)
            return False

        self.current_user = user
        return True

    def get_user_role(self):
        """Get current user role"""
        return self.current_user['role'] if self.current_user else None

    def get_user_id(self):
        """Get current user ID"""
        return self.current_user['id'] if self.current_user else None

    def get_username(self):
        """Get current username"""
        return self.current_user['username'] if self.current_user else None