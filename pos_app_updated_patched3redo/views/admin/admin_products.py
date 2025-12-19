# admin_products.py - ADD ERROR HANDLING
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QInputDialog, QMessageBox, QLineEdit,
    QFormLayout, QDialog, QDialogButtonBox
)
from database.db import get_conn_cursor  # Make sure this import works


class AdminProducts(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.refresh_table()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        title = QLabel('Product Management')
        layout.addWidget(title)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(['ID', 'SKU', 'Name', 'Price', 'Stock'])
        layout.addWidget(self.table)

        btn_layout = QHBoxLayout()
        btn_add = QPushButton('Add Product')
        btn_edit = QPushButton('Edit Selected')
        btn_delete = QPushButton('Delete Selected')
        btn_restock = QPushButton('Restock')
        btn_refresh = QPushButton('Refresh')

        btn_add.clicked.connect(self.add_product)
        btn_edit.clicked.connect(self.edit_selected)
        btn_delete.clicked.connect(self.delete_selected)
        btn_restock.clicked.connect(self.restock_selected)
        btn_refresh.clicked.connect(self.refresh_table)

        btn_layout.addWidget(btn_add)
        btn_layout.addWidget(btn_edit)
        btn_layout.addWidget(btn_delete)
        btn_layout.addWidget(btn_restock)
        btn_layout.addWidget(btn_refresh)
        layout.addLayout(btn_layout)

    def refresh_table(self):
        try:
            with get_conn_cursor() as (conn, cur):
                cur.execute("SELECT id, sku, name, price, quantity FROM inventory ORDER BY name")
                products = cur.fetchall()

                self.table.setRowCount(0)
                for product in products:
                    row = self.table.rowCount()
                    self.table.insertRow(row)
                    self.table.setItem(row, 0, QTableWidgetItem(str(product['id'])))
                    self.table.setItem(row, 1, QTableWidgetItem(product.get('sku') or ''))
                    self.table.setItem(row, 2, QTableWidgetItem(product['name']))
                    self.table.setItem(row, 3, QTableWidgetItem(f"{product['price']:.2f}"))
                    self.table.setItem(row, 4, QTableWidgetItem(str(product['quantity'])))

        except Exception as e:
            QMessageBox.critical(self, 'Database Error', f'Failed to load products: {str(e)}')

    def add_product(self):
        try:
            # Get product details
            name, ok = QInputDialog.getText(self, 'Add Product', 'Product name:')
            if not ok or not name:
                return

            price, ok = QInputDialog.getDouble(self, 'Add Product', 'Price:', min=0.01, decimals=2)
            if not ok:
                return

            stock, ok = QInputDialog.getInt(self, 'Add Product', 'Initial stock:', min=0)
            if not ok:
                return

            sku, ok = QInputDialog.getText(self, 'Add Product', 'SKU (optional):')
            if not ok:
                sku = ''

            # Add to database
            with get_conn_cursor() as (conn, cur):
                cur.execute(
                    """INSERT INTO inventory (sku, name, price, quantity) 
                       VALUES (%s, %s, %s, %s)""",
                    (sku, name, price, stock)
                )
                conn.commit()

            self.refresh_table()
            QMessageBox.information(self, 'Success', 'Product added successfully')

        except Exception as e:
            QMessageBox.critical(self, 'Error', f'Failed to add product: {str(e)}')

    def get_selected_product_id(self):
        row = self.table.currentRow()
        if row < 0:
            return None
        return int(self.table.item(row, 0).text())

    def edit_selected(self):
        product_id = self.get_selected_product_id()
        if not product_id:
            QMessageBox.warning(self, 'Select Product', 'Please select a product first')
            return

        try:
            # Get current product info
            with get_conn_cursor() as (conn, cur):
                cur.execute("SELECT sku, name, price, quantity FROM inventory WHERE id = %s", (product_id,))
                product = cur.fetchone()

                if not product:
                    QMessageBox.warning(self, 'Error', 'Product not found')
                    return

                # Get new values
                name, ok = QInputDialog.getText(self, 'Edit Product', 'Product name:', text=product['name'])
                if not ok or not name:
                    return

                price, ok = QInputDialog.getDouble(self, 'Edit Product', 'Price:',
                                                   value=float(product['price']), min=0.01, decimals=2)
                if not ok:
                    return

                stock, ok = QInputDialog.getInt(self, 'Edit Product', 'Stock:',
                                                value=product['quantity'], min=0)
                if not ok:
                    return

                sku, ok = QInputDialog.getText(self, 'Edit Product', 'SKU:', text=product.get('sku') or '')
                if not ok:
                    sku = product.get('sku') or ''

                # Update database
                cur.execute(
                    """UPDATE inventory 
                       SET sku = %s, name = %s, price = %s, quantity = %s 
                       WHERE id = %s""",
                    (sku, name, price, stock, product_id)
                )
                conn.commit()

            self.refresh_table()
            QMessageBox.information(self, 'Success', 'Product updated successfully')

        except Exception as e:
            QMessageBox.critical(self, 'Error', f'Failed to update product: {str(e)}')

    def delete_selected(self):
        product_id = self.get_selected_product_id()
        if not product_id:
            QMessageBox.warning(self, 'Select Product', 'Please select a product first')
            return

        reply = QMessageBox.question(
            self, 'Confirm Delete',
            'Are you sure you want to delete this product?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                with get_conn_cursor() as (conn, cur):
                    cur.execute("DELETE FROM inventory WHERE id = %s", (product_id,))
                    conn.commit()

                self.refresh_table()
                QMessageBox.information(self, 'Success', 'Product deleted successfully')

            except Exception as e:
                QMessageBox.critical(self, 'Error', f'Failed to delete product: {str(e)}')

    def restock_selected(self):
        product_id = self.get_selected_product_id()
        if not product_id:
            QMessageBox.warning(self, 'Select Product', 'Please select a product first')
            return

        try:
            added, ok = QInputDialog.getInt(self, 'Restock', 'Amount to add:', value=1, min=1)
            if not ok:
                return

            with get_conn_cursor() as (conn, cur):
                cur.execute(
                    "UPDATE inventory SET quantity = quantity + %s WHERE id = %s",
                    (added, product_id)
                )
                conn.commit()

            self.refresh_table()
            QMessageBox.information(self, 'Success', f'Added {added} units to stock')

        except Exception as e:
            QMessageBox.critical(self, 'Error', f'Failed to restock: {str(e)}')