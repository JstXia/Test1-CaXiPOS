# controllers/pos_controller.py
from PyQt6.QtWidgets import QMessageBox
from models.product import ProductModel
from models.sale_model import SaleModel
from services.receipt_service import ReceiptService


class POSController:
    def __init__(self, pos_view, cashier_name):
        self.pos_view = pos_view
        self.cashier_name = cashier_name
        self.cart = []
        self.products = []

    def load_products(self):
        """Load products from database"""
        try:
            self.products = ProductModel.get_all()
            # Transform for view
            return [{
                'id': p['id'],
                'name': p['name'],
                'price': float(p['price']),
                'stock': p['quantity']
            } for p in self.products]
        except Exception as e:
            QMessageBox.warning(self.pos_view, 'Database Error', f'Failed to load products: {str(e)}')
            return []

    def add_to_cart(self, product_id):
        """Add product to cart"""
        try:
            product = next((p for p in self.products if p['id'] == product_id), None)
            if not product:
                QMessageBox.warning(self.pos_view, 'Error', 'Product not found')
                return False

            if product['quantity'] <= 0:
                QMessageBox.warning(self.pos_view, 'Out of Stock', 'Selected product is out of stock')
                return False

            # Check if already in cart
            for item in self.cart:
                if item['pid'] == product_id:
                    if item['qty'] >= product['quantity']:
                        QMessageBox.warning(self.pos_view, 'Stock Limit',
                                            f'Only {product["quantity"]} units available')
                        return False
                    item['qty'] += 1
                    return True

            # Add new item
            self.cart.append({
                'pid': product_id,
                'name': product['name'],
                'qty': 1,
                'price': product['price']
            })
            return True

        except Exception as e:
            QMessageBox.critical(self.pos_view, 'Error', f'Failed to add to cart: {str(e)}')
            return False

    def process_payment(self, payment_method, cash_received=0):
        """Process payment and create sale"""
        if not self.cart:
            QMessageBox.warning(self.pos_view, 'Empty Cart', 'Add items to cart first')
            return None

        # Calculate total
        total = sum(item['qty'] * item['price'] for item in self.cart)

        # Validate cash payment
        if payment_method == 'cash':
            if cash_received < total:
                QMessageBox.warning(self.pos_view, 'Insufficient', 'Cash is less than total')
                return None
            change = cash_received - total
        else:
            change = 0

        try:
            # Create sale in database
            sale_id = SaleModel.create_sale(total, self.cashier_name, self.cart)

            # Generate receipt
            receipt_service = ReceiptService()
            receipt_data = {
                'sale_id': sale_id,
                'store_name': 'CaXiPOS',
                'cashier': self.cashier_name,
                'items': self.cart,
                'total': total,
                'cash': cash_received if payment_method == 'cash' else total,
                'change': change,
                'payment_method': payment_method
            }

            # Clear cart
            self.cart.clear()

            return receipt_data

        except Exception as e:
            QMessageBox.critical(self.pos_view, 'Error', f'Failed to process payment: {str(e)}')
            return None