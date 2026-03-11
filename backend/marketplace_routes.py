from flask import Blueprint, request, jsonify, session
from decorators import login_required
from werkzeug.utils import secure_filename
import json
import os

marketplace_bp = Blueprint('marketplace', __name__)

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
PRODUCTS_FILE = os.path.join(DATA_DIR, 'products.json')
ORDERS_FILE = os.path.join(DATA_DIR, 'orders.json')
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def read_json(file_path):
    if not os.path.exists(file_path):
        return []
    with open(file_path, 'r') as f:
        return json.load(f)

def write_json(file_path, data):
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=4)

@marketplace_bp.route('/products', methods=['GET'])
def get_products():
    return jsonify(read_json(PRODUCTS_FILE))

@marketplace_bp.route('/add-product', methods=['POST'])
@login_required
def add_product():
    # Handle multipart form data for file upload
    user_id = session.get('user_id')
    user_name = session.get('user_name')
    name = request.form.get('name')
    farmer = request.form.get('farmer')
    price = request.form.get('price')
    quantity = request.form.get('quantity')
    location = request.form.get('location')
    
    image_file = request.files.get('image')
    image_url = 'https://images.unsplash.com/photo-1595675024853-0f3ec9098ac7?auto=format&fit=crop&q=80&w=400'
    
    if image_file:
        filename = secure_filename(image_file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        image_file.save(filepath)
        # In a real app, this should be a public URL. For now, we'll store the filename or a relative path.
        image_url = f'/api/marketplace/uploads/{filename}'
    
    products = read_json(PRODUCTS_FILE)
    
    new_product = {
        "id": len(products) + 1,
        "name": name,
        "farmer": user_name,
        "farmer_id": user_id,
        "price": price,
        "quantity": quantity,
        "location": location,
        "image": image_url
    }
    
    products.append(new_product)
    write_json(PRODUCTS_FILE, products)
    return jsonify({"message": "Product added successfully", "product": new_product}), 201

# Add a route to serve uploaded images
@marketplace_bp.route('/uploads/<filename>')
def uploaded_file(filename):
    from flask import send_from_directory
    return send_from_directory(UPLOAD_FOLDER, filename)

@marketplace_bp.route('/buy', methods=['POST'])
@login_required
def buy_product():
    data = request.json
    orders = read_json(ORDERS_FILE)
    user_id = session.get('user_id')
    user_name = session.get('user_name')
    
    # Get product details to store farmer name for easier filtering
    products = read_json(PRODUCTS_FILE)
    product = next((p for p in products if p['id'] == data.get('product_id')), None)
    
    new_order = {
        "id": len(orders) + 1,
        "product_id": data.get('product_id'),
        "product_name": product['name'] if product else "Unknown",
        "customer_id": user_id,
        "customer_name": user_name,
        "phone": data.get('phone'),
        "address": data.get('address'),
        "farmer_id": product['farmer_id'] if product and 'farmer_id' in product else "Unknown",
        "farmer_name": product['farmer'] if product else "Unknown",
        "timestamp": data.get('timestamp'),
        "price": product['price'] if product else 0,
        "quantity": data.get('quantity', 1),
        "status": "Pending"
    }
    
    orders.append(new_order)
    write_json(ORDERS_FILE, orders)
    return jsonify({"message": "Order placed successfully! The farmer will contact you soon.", "order": new_order}), 201

@marketplace_bp.route('/my-orders', methods=['GET'])
@login_required
def get_my_orders():
    user_id = session.get('user_id')
    orders = read_json(ORDERS_FILE)
    # Filter orders by farmer_id
    my_orders = [o for o in orders if o.get('farmer_id') == user_id]
    return jsonify(my_orders)

@marketplace_bp.route('/customer-orders', methods=['GET'])
@login_required
def get_customer_orders():
    user_id = session.get('user_id')
    orders = read_json(ORDERS_FILE)
    # Filter orders by customer_id
    my_orders = [o for o in orders if o.get('customer_id') == user_id]
    return jsonify(my_orders)

@marketplace_bp.route('/stats', methods=['GET'])
def get_stats():
    products = read_json(PRODUCTS_FILE)
    orders = read_json(ORDERS_FILE)
    return jsonify({
        "total_products": len(products),
        "total_orders": len(orders)
    })
