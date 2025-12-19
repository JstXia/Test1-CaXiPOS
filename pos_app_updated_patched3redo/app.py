from flask import Flask, jsonify, request, render_template
from flask_mysqldb import MySQL
import decimal, json, os
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

app.config['MYSQL_HOST'] = os.getenv('MYSQL_HOST', 'localhost')
app.config['MYSQL_USER'] = os.getenv('MYSQL_USER', 'root')
app.config['MYSQL_PASSWORD'] = os.getenv('MYSQL_PASSWORD', '')
app.config['MYSQL_DB'] = os.getenv('MYSQL_DB', 'caxipos')
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'

mysql = MySQL(app)

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, decimal.Decimal):
            return float(obj)
        return super(DecimalEncoder, self).default(obj)


# ============ WEB PAGES ============

@app.route('/')
def home():

    cur = mysql.connection.cursor()

    # Get products
    cur.execute("SELECT id, name, price, quantity FROM inventory ORDER BY name")
    products = cur.fetchall()

    # Use default cashier name
    cashier_name = "Web Cashier"
    cashier_id = 0  # Default ID for web sales

    return render_template('pos_dashboard.html',
                           cashier_id=cashier_id,
                           cashier_name=cashier_name,
                           products=products)


# ============ API ENDPOINTS ============

@app.route('/api/products', methods=['GET'])
def get_products():
    """Get all products"""
    cur = mysql.connection.cursor()
    cur.execute("SELECT id, name, price, quantity as stock FROM inventory ORDER BY name")
    products = cur.fetchall()
    return jsonify(products)


@app.route('/api/checkout', methods=['POST'])
def checkout():
    """Process a sale (for web POS)"""
    data = request.get_json()
    items = data.get('items', [])
    payment_method = data.get('payment_method', 'cash')
    cash_received = data.get('cash_received', 0)

    if not items:
        return jsonify({'error': 'No items in cart'}), 400

    cur = mysql.connection.cursor()

    try:
        # Calculate total and validate stock
        total = 0
        for item in items:
            product_id = item.get('product_id')
            qty = int(item.get('qty', 1))

            cur.execute("SELECT price, quantity FROM inventory WHERE id = %s", (product_id,))
            product = cur.fetchone()

            if not product:
                return jsonify({'error': f'Product ID {product_id} not found'}), 400

            if product['quantity'] < qty:
                return jsonify({'error': f'Insufficient stock for product ID {product_id}'}), 400

            total += float(product['price']) * qty

        # Calculate change
        change = 0
        if payment_method == 'cash':
            if cash_received < total:
                return jsonify({'error': 'Cash received is less than total'}), 400
            change = cash_received - total

        # Create sale record (use "Web" as cashier name)
        cur.execute("""
            INSERT INTO sales (total, cashier) 
            VALUES (%s, %s)
        """, (total, "Web POS"))

        sale_id = cur.lastrowid

        # Add sale items and update inventory
        for item in items:
            product_id = item.get('product_id')
            qty = int(item.get('qty', 1))

            cur.execute("SELECT price FROM inventory WHERE id = %s", (product_id,))
            price = cur.fetchone()['price']

            cur.execute("""
                INSERT INTO sale_items (sale_id, inventory_id, qty, unit_price) 
                VALUES (%s, %s, %s, %s)
            """, (sale_id, product_id, qty, price))

            cur.execute("UPDATE inventory SET quantity = quantity - %s WHERE id = %s", (qty, product_id))

        mysql.connection.commit()

        return jsonify({
            'success': True,
            'sale_id': sale_id,
            'total': total,
            'change': change,
            'message': f'Sale #{sale_id} completed successfully'
        })

    except Exception as e:
        mysql.connection.rollback()
        return jsonify({'error': str(e)}), 500


# ============ START SERVER ============

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)