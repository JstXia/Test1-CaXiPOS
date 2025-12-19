from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QLabel, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLineEdit, QMessageBox, QFrame, QSizePolicy, QComboBox
)
from PyQt6.QtCore import Qt
from theme import LogoLabel
from receipt_window import ReceiptWindow
from datetime import datetime


class CashierPOSWindow(QMainWindow):
    def __init__(self, cashier_id, cashier_name='cashier', logo_path=None):
        super().__init__()
        self.cashier_id = cashier_id
        self.cashier_name = cashier_name
        self.logo_path = logo_path
        self.setWindowTitle('CaXiPOS - POS')
        self.setMinimumSize(1000, 600)
        self.products = []  # Will store database products
        self.cart = []
        self.setup_ui()
        self.load_products_from_db()

    def setup_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        layout = QHBoxLayout(root)

        left = QFrame()
        left.setMinimumWidth(520)
        left_layout = QVBoxLayout(left)
        header = QHBoxLayout()
        logo = LogoLabel(logo_path=self.logo_path, max_width=120)
        logo.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        header.addWidget(logo)
        title = QLabel(f'Cashier: {self.cashier_name}')
        title.setStyleSheet('font-weight:bold; margin-left:8px;')
        header.addWidget(title)
        header.addStretch()
        left_layout.addLayout(header)

        self.search = QLineEdit()
        self.search.setPlaceholderText('Search products (filter by name)')
        self.search.textChanged.connect(self.refresh_products)
        left_layout.addWidget(self.search)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(['ID', 'Name', 'Price', 'Stock'])
        left_layout.addWidget(self.table)

        btn_add = QPushButton('Add Selected to Cart')
        btn_add.clicked.connect(self.add_selected_to_cart)
        left_layout.addWidget(btn_add)

        right = QFrame()
        right_layout = QVBoxLayout(right)
        cart_title = QLabel('Cart')
        right_layout.addWidget(cart_title)
        self.cart_table = QTableWidget(0, 4)
        self.cart_table.setHorizontalHeaderLabels(['Name', 'Qty', 'Price', 'Total'])
        right_layout.addWidget(self.cart_table)

        # In setup_ui() method, add this after the payment layout:
        # Add web POS button
        web_layout = QHBoxLayout()
        btn_web_pos = QPushButton('Open Web POS in Browser')
        btn_web_pos.clicked.connect(self.open_web_pos)
        web_layout.addWidget(btn_web_pos)
        right_layout.addLayout(web_layout)

        # Payment method selection
        payment_layout = QHBoxLayout()
        payment_label = QLabel('Payment Method:')
        self.payment_combo = QComboBox()
        self.payment_combo.addItems(['Cash', 'Credit Card', 'Mobile Payment', 'Gcash', 'PayMaya'])
        payment_layout.addWidget(payment_label)
        payment_layout.addWidget(self.payment_combo)
        right_layout.addLayout(payment_layout)

        pay_layout = QHBoxLayout()
        self.total_lbl = QLabel('Total: 0.00')
        self.cash_in = QLineEdit()
        self.cash_in.setPlaceholderText('Cash received')
        btn_pay = QPushButton('Pay & Print Receipt')
        btn_pay.clicked.connect(self.handle_payment)
        pay_layout.addWidget(self.total_lbl)
        pay_layout.addWidget(self.cash_in)
        pay_layout.addWidget(btn_pay)
        right_layout.addLayout(pay_layout)

        layout.addWidget(left)
        layout.addWidget(right, 1)

    def open_web_pos(self):
        """Open web version of POS in browser - SIMPLIFIED"""
        import webbrowser
        import subprocess
        import sys
        import os
        import time
        import socket
        from PyQt6.QtWidgets import QMessageBox

        # Simple function - just try to open the browser
        url = 'http://localhost:5000'

        # Check if Flask is running
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            result = sock.connect_ex(('localhost', 5000))
            sock.close()

            if result != 0:
                # Flask not running, try to start it
                flask_path = os.path.join(os.path.dirname(__file__), 'app.py')

                if os.path.exists(flask_path):
                    try:
                        # Start Flask in background
                        subprocess.Popen(
                            [sys.executable, flask_path],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
                        )
                        time.sleep(2)  # Give it time to start
                    except:
                        pass

        except:
            pass  # Ignore connection errors

        # Open browser
        try:
            webbrowser.open(url)
            QMessageBox.information(
                self, 'Web POS',
                f'Opening web POS in browser...\n\nURL: {url}\n\n'
                'If page does not load, make sure Flask server is running.'
            )
        except:
            QMessageBox.warning(
                self, 'Error',
                f'Could not open browser.\n\nPlease manually open: {url}'
            )

    def load_products_from_db(self):
        """Load products from database - FIXED FOR YOUR SCHEMA"""
        try:
            from database.db import get_conn_cursor
            with get_conn_cursor() as (conn, cur):
                # Use quantity not stock
                cur.execute("SELECT id, name, price, quantity FROM inventory ORDER BY name")
                rows = cur.fetchall()
                self.products = []
                for row in rows:
                    self.products.append({
                        'id': row['id'],
                        'name': row['name'],
                        'price': float(row['price']),
                        'stock': row['quantity']  # Map quantity to stock
                    })
                self.refresh_products()
        except Exception as e:
            QMessageBox.warning(self, 'Database Error', f'Failed to load products: {str(e)}')
            self.products = []

    def refresh_products(self):
        """Refresh product table with filtered results"""
        q = self.search.text().lower()
        self.table.setRowCount(0)

        for p in self.products:
            if q and q not in p['name'].lower():
                continue

            r = self.table.rowCount()
            self.table.insertRow(r)

            # ID column
            self.table.setItem(r, 0, QTableWidgetItem(str(p['id'])))

            # Name column
            self.table.setItem(r, 1, QTableWidgetItem(p['name']))

            # Price column
            price_text = f"{p['price']:.2f}" if p['stock'] > 0 else "Out of Stock"
            price_item = QTableWidgetItem(price_text)
            if p['stock'] <= 0:
                price_item.setForeground(Qt.GlobalColor.red)
            self.table.setItem(r, 2, price_item)

            # Stock column
            stock_item = QTableWidgetItem(str(p['stock']))
            if p['stock'] <= 0:
                stock_item.setForeground(Qt.GlobalColor.red)
            self.table.setItem(r, 3, stock_item)

    def add_selected_to_cart(self):
        """Add selected product to cart"""
        r = self.table.currentRow()
        if r < 0:
            QMessageBox.warning(self, 'Select', 'Choose a product first')
            return

        try:
            # Get product ID from table
            pid_item = self.table.item(r, 0)
            if not pid_item:
                return

            pid = int(pid_item.text())

            # Find product in database list
            product = None
            for p in self.products:
                if p['id'] == pid:
                    product = p
                    break

            if not product:
                QMessageBox.warning(self, 'Error', 'Product not found')
                return

            # Check stock
            if product['stock'] <= 0:
                QMessageBox.warning(self, 'Out of Stock', 'Selected product is out of stock')
                return

            # Check if already in cart
            for item in self.cart:
                if item['pid'] == pid:
                    if item['qty'] >= product['stock']:
                        QMessageBox.warning(self, 'Stock Limit', f'Only {product["stock"]} units available')
                        return
                    item['qty'] += 1
                    self.refresh_cart()
                    return

            # Add new item to cart
            self.cart.append({
                'pid': pid,
                'name': product['name'],
                'qty': 1,
                'price': product['price']
            })

            self.refresh_cart()

        except Exception as e:
            QMessageBox.critical(self, 'Error', f'Failed to add to cart: {str(e)}')

    def refresh_cart(self):
        """Refresh cart display and calculate total"""
        self.cart_table.setRowCount(0)
        total = 0.0

        for item in self.cart:
            r = self.cart_table.rowCount()
            self.cart_table.insertRow(r)
            self.cart_table.setItem(r, 0, QTableWidgetItem(item['name']))
            self.cart_table.setItem(r, 1, QTableWidgetItem(str(item['qty'])))
            self.cart_table.setItem(r, 2, QTableWidgetItem(f"{item['price']:.2f}"))
            item_total = item['qty'] * item['price']
            self.cart_table.setItem(r, 3, QTableWidgetItem(f"{item_total:.2f}"))
            total += item_total

        self.total = total
        self.total_lbl.setText(f'Total: {total:.2f}')

    def save_sale_to_db(self, cash_received, change):
        """Save sale to database and return sale ID - FIXED FOR YOUR SCHEMA"""
        from database.db import get_conn_cursor

        try:
            with get_conn_cursor() as (conn, cur):
                # Get payment method
                payment_method = self.payment_combo.currentText().lower().replace(' ', '_')

                # INSERT into sales table - NOTE: using cashier_name (string) not cashier_id
                cur.execute(
                    """INSERT INTO sales (total, cashier) 
                       VALUES (%s, %s)""",
                    (self.total, self.cashier_name)  # Using cashier_name for cashier field
                )
                sale_id = cur.lastrowid

                # Add sale items and update inventory (quantity field, not stock)
                for item in self.cart:
                    # Insert into sale_items
                    cur.execute(
                        """INSERT INTO sale_items (sale_id, inventory_id, qty, unit_price) 
                           VALUES (%s, %s, %s, %s)""",
                        (sale_id, item['pid'], item['qty'], item['price'])
                    )
                    # Update inventory (quantity column, not stock)
                    cur.execute(
                        "UPDATE inventory SET quantity = quantity - %s WHERE id = %s",
                        (item['qty'], item['pid'])
                    )

                conn.commit()
                return sale_id

        except Exception as e:
            # Add more detailed error info
            error_msg = f"Database error: {str(e)}\n"
            error_msg += f"Cashier: {self.cashier_name}\n"
            error_msg += f"Total: {self.total}\n"
            error_msg += f"Cart items: {len(self.cart)}"
            raise Exception(error_msg)

    def handle_payment(self):
        """Handle payment process"""
        # Get payment method
        payment_method = self.payment_combo.currentText().lower().replace(' ', '_')

        if payment_method == 'cash':
            try:
                cash = float(self.cash_in.text())
            except Exception:
                QMessageBox.warning(self, 'Input', 'Enter valid cash amount')
                return

            if cash < self.total:
                QMessageBox.warning(self, 'Insufficient', 'Cash is less than total')
                return
            change = cash - self.total
            cash_received = cash
        else:
            # For non-cash payments, assume exact amount
            cash_received = self.total
            change = 0.0
            self.cash_in.setText(f"{self.total:.2f}")

        # Check if cart is empty
        if not self.cart:
            QMessageBox.warning(self, 'Empty Cart', 'Add items to cart first')
            return

        # Save to database
        try:
            sale_id = self.save_sale_to_db(cash_received, change)

            # Show receipt
            self.receipt_window = ReceiptWindow(
                store_name='CaXiPOS',
                cashier=self.cashier_name,
                items=self.cart,
                total=self.total,
                cash=cash_received,
                change=change
            )
            self.receipt_window.exec()

            # Clear cart and reload products
            self.cart = []
            self.refresh_cart()
            self.cash_in.clear()
            self.load_products_from_db()

            QMessageBox.information(self, 'Success', f'Sale #{sale_id} completed successfully')

            # Update AdminReports if exists
            try:
                from PyQt6.QtWidgets import QApplication
                from views.admin.admin_reports import AdminReports

                for w in QApplication.topLevelWidgets():
                    if hasattr(w, '__class__') and w.__class__.__name__ == 'AdminMainWindow':
                        rpt = w.findChild(AdminReports)
                        if rpt and hasattr(rpt, 'transactions'):
                            rpt.transactions.append({
                                'datetime': datetime.now().isoformat(),
                                'cashier': self.cashier_name,
                                'items': self.cart.copy(),
                                'total': self.total,
                                'payment_method': payment_method
                            })
            except Exception:
                pass  # Silent fail for compatibility

        except Exception as e:
            QMessageBox.critical(self, 'Error', f'Failed to save sale: {str(e)}')