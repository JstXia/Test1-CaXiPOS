# controllers/admin_controller.py
from PyQt6.QtWidgets import QMessageBox, QInputDialog
from models.product import ProductModel
from models.user import UserModel
from models.sale_model import SaleModel
from views.admin.admin_cashiers import AdminCashiers
from views.admin.admin_products import AdminProducts
from views.admin.admin_reports import AdminReports
from views.admin.admin_dashboard import AdminDashboard
import logging

logger = logging.getLogger(__name__)


class AdminController:
    """Controller for admin functionality"""

    def __init__(self, admin_main_window):
        self.admin_window = admin_main_window
        self.dashboard = None
        self.products_view = None
        self.cashiers_view = None
        self.reports_view = None

    def initialize_views(self):
        """Initialize all admin views"""
        try:
            self.dashboard = AdminDashboard()
            self.products_view = AdminProducts()
            self.cashiers_view = AdminCashiers()
            self.reports_view = AdminReports()

            # Connect signals for products view
            if self.products_view:
                self.products_view.btn_add.clicked.connect(self.add_product)
                self.products_view.btn_edit.clicked.connect(self.edit_product)
                self.products_view.btn_delete.clicked.connect(self.delete_product)
                self.products_view.btn_restock.clicked.connect(self.restock_product)
                self.products_view.btn_refresh.clicked.connect(self.refresh_products)

            # Connect signals for cashiers view
            if self.cashiers_view:
                self.cashiers_view.btn_add.clicked.connect(self.add_cashier)
                self.cashiers_view.btn_edit.clicked.connect(self.edit_cashier)
                self.cashiers_view.btn_delete.clicked.connect(self.delete_cashier)

            # Connect signals for reports view
            if self.reports_view:
                self.reports_view.btn_view.clicked.connect(self.view_report)
                self.reports_view.btn_export.clicked.connect(self.export_report)

            # Initial data load
            self.refresh_dashboard()
            self.refresh_products()
            self.refresh_cashiers()

        except Exception as e:
            logger.error(f"Error initializing admin views: {e}")
            QMessageBox.critical(self.admin_window, 'Error', f'Failed to initialize admin interface: {str(e)}')

    def refresh_dashboard(self):
        """Refresh dashboard statistics"""
        try:
            if self.dashboard:
                stats = SaleModel.get_dashboard_stats()
                self.dashboard.load_stats(stats)
        except Exception as e:
            logger.error(f"Error refreshing dashboard: {e}")

    def refresh_products(self):
        """Refresh products view"""
        try:
            if self.products_view:
                products = ProductModel.get_all()
                self.products_view.refresh_table(products)
        except Exception as e:
            logger.error(f"Error refreshing products: {e}")
            QMessageBox.critical(self.admin_window, 'Error', f'Failed to load products: {str(e)}')

    def refresh_cashiers(self):
        """Refresh cashiers view"""
        try:
            if self.cashiers_view:
                cashiers = UserModel.get_all_cashiers()
                self.cashiers_view.refresh(cashiers)
        except Exception as e:
            logger.error(f"Error refreshing cashiers: {e}")
            QMessageBox.critical(self.admin_window, 'Error', f'Failed to load cashiers: {str(e)}')

    def add_product(self):
        """Add a new product"""
        try:
            # Get product details from user
            name, ok = QInputDialog.getText(self.admin_window, 'Add Product', 'Product name:')
            if not ok or not name:
                return

            price, ok = QInputDialog.getDouble(self.admin_window, 'Add Product', 'Price:', min=0.01, decimals=2)
            if not ok:
                return

            stock, ok = QInputDialog.getInt(self.admin_window, 'Add Product', 'Initial stock:', min=0)
            if not ok:
                return

            sku, ok = QInputDialog.getText(self.admin_window, 'Add Product', 'SKU (optional):')
            if not ok:
                sku = ''

            # Create product
            product_id = ProductModel.create(sku, name, price, stock)

            # Refresh view
            self.refresh_products()
            self.refresh_dashboard()

            QMessageBox.information(self.admin_window, 'Success',
                                    f'Product "{name}" added successfully (ID: {product_id})')

        except Exception as e:
            logger.error(f"Error adding product: {e}")
            QMessageBox.critical(self.admin_window, 'Error', f'Failed to add product: {str(e)}')

    def edit_product(self):
        """Edit selected product"""
        try:
            if not self.products_view:
                return

            product_id = self.products_view.get_selected_product_id()
            if not product_id:
                QMessageBox.warning(self.admin_window, 'Select Product', 'Please select a product first')
                return

            # Get current product info
            product = ProductModel.get_by_id(product_id)
            if not product:
                QMessageBox.warning(self.admin_window, 'Error', 'Product not found')
                return

            # Get updated values
            name, ok = QInputDialog.getText(
                self.admin_window, 'Edit Product', 'Product name:',
                text=product['name']
            )
            if not ok or not name:
                return

            price, ok = QInputDialog.getDouble(
                self.admin_window, 'Edit Product', 'Price:',
                value=float(product['price']), min=0.01, decimals=2
            )
            if not ok:
                return

            stock, ok = QInputDialog.getInt(
                self.admin_window, 'Edit Product', 'Stock:',
                value=product['quantity'], min=0
            )
            if not ok:
                return

            sku, ok = QInputDialog.getText(
                self.admin_window, 'Edit Product', 'SKU:',
                text=product.get('sku') or ''
            )
            if not ok:
                sku = product.get('sku') or ''

            # Update product
            ProductModel.update(product_id, sku, name, price, stock)

            # Refresh view
            self.refresh_products()
            self.refresh_dashboard()

            QMessageBox.information(self.admin_window, 'Success', f'Product "{name}" updated successfully')

        except Exception as e:
            logger.error(f"Error editing product: {e}")
            QMessageBox.critical(self.admin_window, 'Error', f'Failed to update product: {str(e)}')

    def delete_product(self):
        """Delete selected product"""
        try:
            if not self.products_view:
                return

            product_id = self.products_view.get_selected_product_id()
            if not product_id:
                QMessageBox.warning(self.admin_window, 'Select Product', 'Please select a product first')
                return

            # Confirm deletion
            reply = QMessageBox.question(
                self.admin_window, 'Confirm Delete',
                'Are you sure you want to delete this product?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                # Delete product
                ProductModel.delete(product_id)

                # Refresh view
                self.refresh_products()
                self.refresh_dashboard()

                QMessageBox.information(self.admin_window, 'Success', 'Product deleted successfully')

        except Exception as e:
            logger.error(f"Error deleting product: {e}")
            QMessageBox.critical(self.admin_window, 'Error', f'Failed to delete product: {str(e)}')

    def restock_product(self):
        """Restock selected product"""
        try:
            if not self.products_view:
                return

            product_id = self.products_view.get_selected_product_id()
            if not product_id:
                QMessageBox.warning(self.admin_window, 'Select Product', 'Please select a product first')
                return

            # Get amount to add
            added, ok = QInputDialog.getInt(
                self.admin_window, 'Restock', 'Amount to add:',
                value=1, min=1
            )
            if not ok:
                return

            # Restock product
            ProductModel.restock(product_id, added)

            # Refresh view
            self.refresh_products()
            self.refresh_dashboard()

            QMessageBox.information(self.admin_window, 'Success', f'Added {added} units to stock')

        except Exception as e:
            logger.error(f"Error restocking product: {e}")
            QMessageBox.critical(self.admin_window, 'Error', f'Failed to restock product: {str(e)}')

    def add_cashier(self):
        """Add a new cashier"""
        try:
            if not self.cashiers_view:
                return

            # Get cashier details
            username, ok = QInputDialog.getText(
                self.admin_window, 'Add Cashier', 'Cashier username:'
            )
            if not ok or not username:
                return

            password, ok = QInputDialog.getText(
                self.admin_window, 'Password', 'Password for cashier:'
            )
            if not ok or not password:
                return

            # Create cashier
            cashier_id = UserModel.create_cashier(username, password)

            # Refresh view
            self.refresh_cashiers()

            QMessageBox.information(
                self.admin_window, 'Success',
                f'Cashier "{username}" added successfully (ID: {cashier_id})'
            )

        except Exception as e:
            logger.error(f"Error adding cashier: {e}")
            QMessageBox.critical(self.admin_window, 'Error', f'Failed to add cashier: {str(e)}')

    def edit_cashier(self):
        """Edit selected cashier"""
        try:
            if not self.cashiers_view:
                return

            cashier_id = self.cashiers_view.get_selected_cashier_id()
            if not cashier_id:
                QMessageBox.warning(self.admin_window, 'Select Cashier', 'Please select a cashier first')
                return

            # Get current cashier info
            cashier = self.cashiers_view.get_selected_cashier()
            if not cashier:
                return

            # Get new username
            username, ok = QInputDialog.getText(
                self.admin_window, 'Edit Cashier', 'Username:',
                text=cashier['username']
            )
            if not ok or not username:
                return

            # Update cashier
            UserModel.update_cashier(cashier_id, username)

            # Refresh view
            self.refresh_cashiers()

            QMessageBox.information(self.admin_window, 'Success', 'Cashier updated successfully')

        except Exception as e:
            logger.error(f"Error editing cashier: {e}")
            QMessageBox.critical(self.admin_window, 'Error', f'Failed to update cashier: {str(e)}')

    def delete_cashier(self):
        """Delete selected cashier"""
        try:
            if not self.cashiers_view:
                return

            cashier_id = self.cashiers_view.get_selected_cashier_id()
            if not cashier_id:
                QMessageBox.warning(self.admin_window, 'Select Cashier', 'Please select a cashier first')
                return

            # Confirm deletion
            reply = QMessageBox.question(
                self.admin_window, 'Confirm Delete',
                'Are you sure you want to delete this cashier?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                # Get cashier info before deletion for message
                cashier = self.cashiers_view.get_selected_cashier()

                # Delete cashier
                UserModel.delete_cashier(cashier_id)

                # Refresh view
                self.refresh_cashiers()

                QMessageBox.information(
                    self.admin_window, 'Success',
                    f'Cashier "{cashier["username"]}" deleted successfully'
                )

        except Exception as e:
            logger.error(f"Error deleting cashier: {e}")
            QMessageBox.critical(self.admin_window, 'Error', f'Failed to delete cashier: {str(e)}')

    def view_report(self):
        """View sales report for selected date"""
        try:
            if not self.reports_view:
                return

            # Get date from view
            report_date = self.reports_view.get_selected_date()

            # Get sales data
            sales = SaleModel.get_sales_by_date(report_date)

            # Format report
            report_text = self.format_report(sales, report_date)

            # Display report
            self.reports_view.display_report(report_text)

        except Exception as e:
            logger.error(f"Error viewing report: {e}")
            QMessageBox.critical(self.admin_window, 'Error', f'Failed to generate report: {str(e)}')

    def export_report(self):
        """Export sales report to CSV"""
        try:
            if not self.reports_view:
                return

            # Get date from view
            report_date = self.reports_view.get_selected_date()

            # Get sales data
            sales = SaleModel.get_sales_by_date(report_date)

            # Export to CSV
            filepath = self.reports_view.get_export_filepath()
            if filepath:
                SaleModel.export_to_csv(sales, filepath, report_date)
                QMessageBox.information(
                    self.admin_window, 'Success',
                    f'Report exported to {filepath}'
                )

        except Exception as e:
            logger.error(f"Error exporting report: {e}")
            QMessageBox.critical(self.admin_window, 'Error', f'Failed to export report: {str(e)}')

    def format_report(self, sales, date):
        """Format sales data into readable report"""
        if not sales:
            return f"No sales found for {date}"

        total_sales = 0
        transaction_count = 0
        report_lines = []

        report_lines.append(f"SALES REPORT FOR {date}")
        report_lines.append("=" * 50)

        for sale in sales:
            time_str = sale['created_at'].strftime('%H:%M:%S')
            cashier = sale.get('cashier', 'Unknown')
            total = float(sale['total'])

            report_lines.append(f"{time_str} | {cashier} | ${total:.2f}")
            total_sales += total
            transaction_count += 1

        report_lines.append("=" * 50)
        report_lines.append(f"Total Sales: ${total_sales:.2f}")
        report_lines.append(f"Transactions: {transaction_count}")

        if transaction_count > 0:
            avg_sale = total_sales / transaction_count
            report_lines.append(f"Average Sale: ${avg_sale:.2f}")

        return "\n".join(report_lines)

    def get_view(self, view_name):
        """Get specific admin view"""
        views = {
            'dashboard': self.dashboard,
            'products': self.products_view,
            'cashiers': self.cashiers_view,
            'reports': self.reports_view
        }
        return views.get(view_name)

    def cleanup(self):
        """Cleanup resources"""
        self.dashboard = None
        self.products_view = None
        self.cashiers_view = None
        self.reports_view = None