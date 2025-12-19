# controllers/app_controller.py
import sys
from PyQt6.QtWidgets import QMessageBox, QTableWidgetItem
import logging

# Import views from correct locations based on your file tree
from views.admin.admin_main import AdminMainWindow
from views.cashier.cashier_pos import CashierPOSWindow
from views.ui.login_window import LoginWindow  # Assuming login_window.py is in ui folder

# Import controllers
from controllers.auth_controller import AuthController
from controllers.pos_controller import POSController
from controllers.admin_controller import AdminController

logger = logging.getLogger(__name__)


class AppController:
    """Main application controller"""

    def __init__(self, logo_path=None):
        self.logo_path = logo_path
        self.current_window = None
        self.auth_controller = None
        self.pos_controller = None
        self.admin_controller = None
        self.login_window = None

    def start(self):
        """Start the application with login screen"""
        try:
            self.show_login()
        except Exception as e:
            logger.error(f"Failed to start application: {e}")
            QMessageBox.critical(None, 'Fatal Error', f'Failed to start application: {str(e)}')
            sys.exit(1)

    def show_login(self):
        """Show login screen"""
        try:
            self.login_window = LoginWindow(logo_path=self.logo_path)
            self.login_window.setWindowTitle('CaXiPOS - Login')
            self.login_window.setMinimumSize(900, 520)

            # Connect signals - Use the actual method names from your login_window.py
            # Based on your login_window.py content:
            self.login_window.btn_login.clicked.connect(self.handle_login)
            self.login_window.btn_exit.clicked.connect(self.login_window.close)

            self.current_window = self.login_window
            self.login_window.show()

        except Exception as e:
            logger.error(f"Failed to show login window: {e}")
            QMessageBox.critical(None, 'Error', f'Failed to initialize login screen: {str(e)}')

    def handle_login(self):
        """Handle login attempt"""
        try:
            # Get credentials from login window
            # Based on your login_window.py, get credentials like this:
            username = self.login_window.user_in.text().strip()
            password = self.login_window.pass_in.text().strip()

            # For admin fallback (from your original code)
            if username == 'admin' and password == 'admin123':
                self.show_admin_dashboard('admin')
                return

            # Initialize auth controller
            self.auth_controller = AuthController(self.login_window)

            # Authenticate
            if self.auth_controller.authenticate(username, password):
                self.route_user(username)
            else:
                # Error already shown by auth_controller
                pass

        except Exception as e:
            logger.error(f"Login error: {e}")
            QMessageBox.critical(self.login_window, 'Error', f'Login failed: {str(e)}')

    def route_user(self, username):
        """Route user based on role"""
        try:
            role = self.auth_controller.get_user_role()
            user_id = self.auth_controller.get_user_id()

            if role == 'admin':
                self.show_admin_dashboard(username)
            elif role == 'cashier':
                self.show_cashier_pos(user_id, username)
            else:
                QMessageBox.warning(self.login_window, 'Access Denied',
                                    'Your account role is not authorized')

        except Exception as e:
            logger.error(f"Routing error: {e}")
            QMessageBox.critical(self.login_window, 'Error', f'Failed to open dashboard: {str(e)}')

    def show_admin_dashboard(self, username):
        """Show admin dashboard"""
        try:
            # Close login window
            self.login_window.close()
            self.login_window = None

            # Create admin window
            admin_window = AdminMainWindow(username=username, logo_path=self.logo_path)

            # Initialize admin controller
            self.admin_controller = AdminController(admin_window)
            self.admin_controller.initialize_views()

            # Show window
            admin_window.show()
            self.current_window = admin_window

        except Exception as e:
            logger.error(f"Failed to show admin dashboard: {e}")
            QMessageBox.critical(None, 'Error', f'Failed to open admin dashboard: {str(e)}')
            self.show_login()  # Fall back to login

    def show_cashier_pos(self, cashier_id, username):
        """Show cashier POS"""
        try:
            # Close login window
            self.login_window.close()
            self.login_window = None

            # Create cashier window
            cashier_window = CashierPOSWindow(
                cashier_id=cashier_id,
                cashier_name=username,
                logo_path=self.logo_path
            )

            # Initialize POS controller
            self.pos_controller = POSController(cashier_window, username)

            # Load products
            products = self.pos_controller.load_products()

            # Connect signals - adjust based on your cashier_pos.py method names
            cashier_window.btn_add.clicked.connect(
                lambda: self.handle_add_to_cart(self.pos_controller, cashier_window)
            )
            cashier_window.btn_pay.clicked.connect(
                lambda: self.handle_payment(self.pos_controller, cashier_window)
            )
            cashier_window.btn_web_pos.clicked.connect(cashier_window.open_web_pos)

            # Setup search functionality
            if hasattr(cashier_window.search, 'textChanged'):
                cashier_window.search.textChanged.connect(
                    lambda: self.filter_products(self.pos_controller, cashier_window)
                )

            # Show window
            cashier_window.show()
            self.current_window = cashier_window

            # Update product table
            self.update_product_table(cashier_window, products)

        except Exception as e:
            logger.error(f"Failed to show cashier POS: {e}")
            QMessageBox.critical(None, 'Error', f'Failed to open cashier POS: {str(e)}')
            self.show_login()  # Fall back to login

    def filter_products(self, pos_controller, cashier_window):
        """Filter products based on search"""
        try:
            search_text = cashier_window.search.text().lower()
            products = pos_controller.load_products()
            filtered = [p for p in products if search_text in p['name'].lower()]

            # Update the table - need to check your cashier_pos.py method names
            if hasattr(cashier_window, 'refresh_products'):
                # Call the existing method
                cashier_window.products = filtered
                cashier_window.refresh_products()
            else:
                # Manual update
                self.update_product_table(cashier_window, filtered)

        except Exception as e:
            logger.error(f"Filter error: {e}")

    def handle_add_to_cart(self, pos_controller, cashier_window):
        """Handle adding product to cart"""
        try:
            # Get selected product ID from table
            row = cashier_window.table.currentRow()
            if row < 0:
                QMessageBox.warning(cashier_window, 'Select', 'Choose a product first')
                return

            # Get product ID from table
            pid_item = cashier_window.table.item(row, 0)
            if not pid_item:
                return

            product_id = int(pid_item.text())

            # Add to cart via controller
            if pos_controller.add_to_cart(product_id):
                # Update cart display
                total = sum(item['qty'] * item['price'] for item in pos_controller.cart)

                # Clear and refresh cart table
                cashier_window.cart_table.setRowCount(0)
                for item in pos_controller.cart:
                    row = cashier_window.cart_table.rowCount()
                    cashier_window.cart_table.insertRow(row)
                    cashier_window.cart_table.setItem(row, 0, QTableWidgetItem(item['name']))
                    cashier_window.cart_table.setItem(row, 1, QTableWidgetItem(str(item['qty'])))
                    cashier_window.cart_table.setItem(row, 2, QTableWidgetItem(f"{item['price']:.2f}"))
                    item_total = item['qty'] * item['price']
                    cashier_window.cart_table.setItem(row, 3, QTableWidgetItem(f"{item_total:.2f}"))

                # Update total label
                cashier_window.total_lbl.setText(f'Total: {total:.2f}')

        except Exception as e:
            logger.error(f"Add to cart error: {e}")
            QMessageBox.critical(cashier_window, 'Error', f'Failed to add to cart: {str(e)}')

    def handle_payment(self, pos_controller, cashier_window):
        """Handle payment process"""
        try:
            # Get payment info
            payment_method = cashier_window.payment_combo.currentText().lower().replace(' ', '_')

            # Get cash amount if payment is cash
            cash_received = 0
            if payment_method == 'cash':
                try:
                    cash_received = float(cashier_window.cash_in.text())
                except ValueError:
                    QMessageBox.warning(cashier_window, 'Input', 'Enter valid cash amount')
                    return

            # Process payment via controller
            receipt_data = pos_controller.process_payment(payment_method, cash_received)

            if receipt_data:
                # Show receipt
                from views.ui.receipt_window import ReceiptWindow
                receipt_window = ReceiptWindow(
                    store_name='CaXiPOS',
                    cashier=receipt_data['cashier'],
                    items=receipt_data['items'],
                    total=receipt_data['total'],
                    cash=receipt_data['cash'],
                    change=receipt_data['change']
                )
                receipt_window.exec()

                # Clear cart and reload products
                cashier_window.cart = []
                cashier_window.refresh_cart()
                cashier_window.cash_in.clear()
                cashier_window.load_products_from_db()

                QMessageBox.information(cashier_window, 'Success',
                                        f'Sale #{receipt_data["sale_id"]} completed successfully')

        except Exception as e:
            logger.error(f"Payment error: {e}")
            QMessageBox.critical(cashier_window, 'Error', f'Failed to process payment: {str(e)}')

    def update_product_table(self, cashier_window, products):
        """Update product table with data"""
        try:
            # This is a simplified version - adjust based on your actual cashier_pos.py
            # You might want to call the existing refresh_products() method instead
            cashier_window.table.setRowCount(0)

            for product in products:
                row = cashier_window.table.rowCount()
                cashier_window.table.insertRow(row)

                # ID
                cashier_window.table.setItem(row, 0, QTableWidgetItem(str(product['id'])))
                # Name
                cashier_window.table.setItem(row, 1, QTableWidgetItem(product['name']))
                # Price
                price_text = f"{product['price']:.2f}" if product['stock'] > 0 else "Out of Stock"
                price_item = QTableWidgetItem(price_text)
                cashier_window.table.setItem(row, 2, price_item)
                # Stock
                stock_item = QTableWidgetItem(str(product['stock']))
                cashier_window.table.setItem(row, 3, stock_item)

        except Exception as e:
            logger.error(f"Update product table error: {e}")

    def cleanup(self):
        """Cleanup all controllers and windows"""
        try:
            if self.login_window:
                self.login_window.close()
                self.login_window = None

            if self.current_window:
                self.current_window.close()
                self.current_window = None

            self.auth_controller = None
            self.pos_controller = None
            self.admin_controller = None

        except Exception as e:
            logger.error(f"Cleanup error: {e}")