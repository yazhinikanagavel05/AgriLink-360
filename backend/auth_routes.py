from flask import Blueprint, request, jsonify, session, redirect, url_for, flash, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
import json
import os
import uuid

auth_bp = Blueprint('auth', __name__)

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
USERS_FILE = os.path.join(DATA_DIR, 'users.json')
PRODUCTS_FILE = os.path.join(DATA_DIR, 'products.json')
ORDERS_FILE = os.path.join(DATA_DIR, 'orders.json')
YIELD_FILE = os.path.join(DATA_DIR, 'yield_records.json')

def read_json(file_path):
    if not os.path.exists(file_path):
        return []
    with open(file_path, 'r') as f:
        try:
            return json.load(f)
        except:
            return []

def write_json(file_path, data):
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=4)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.json
    users = read_json(USERS_FILE)
    
    if any(u['email'] == data.get('email') for u in users):
        return jsonify({"error": "Email already registered"}), 400
    
    new_user = {
        "id": f"farmer_{str(uuid.uuid4())[:8]}",
        "name": data.get('name'),
        "email": data.get('email'),
        "password_hash": generate_password_hash(data.get('password')),
        "location": data.get('location'),
        "role": data.get('role', 'farmer') # Default role is farmer
    }
    
    users.append(new_user)
    write_json(USERS_FILE, users)
    return jsonify({"message": "Registration successful!", "user_id": new_user['id']}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    users = read_json(USERS_FILE)
    
    user = next((u for u in users if u['email'] == data.get('email')), None)
    
    if user and check_password_hash(user['password_hash'], data.get('password')):
        session['user_id'] = user['id']
        session['user_name'] = user['name']
        session['role'] = user.get('role', 'farmer')
        return jsonify({
            "message": "Login successful!",
            "user": {
                "id": user['id'],
                "name": user['name'],
                "role": user.get('role', 'farmer')
            }
        }), 200
    
    return jsonify({"error": "Invalid email or password"}), 401

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect('/login.html')

@auth_bp.route('/current_user')
def get_current_user():
    if 'user_id' in session:
        return jsonify({
            "logged_in": True,
            "user_id": session['user_id'],
            "name": session.get('user_name'),
            "role": session.get('role')
        })
    return jsonify({"logged_in": False})

@auth_bp.route('/farmer_analytics')
def farmer_analytics():
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 401
    
    user_id = session['user_id']
    products = read_json(PRODUCTS_FILE)
    orders = read_json(ORDERS_FILE)
    yields = read_json(YIELD_FILE)
    
    # Filter by user_id
    my_products = [p for p in products if p.get('farmer_id') == user_id]
    my_orders = [o for o in orders if o.get('farmer_id') == user_id]
    my_yields = [y for y in yields if y.get('farmer_id') == user_id]
    
    avg_yield = sum(y.get('predicted_yield', 0) for y in my_yields) / len(my_yields) if my_yields else 0
    total_revenue = 0
    for o in my_orders:
        try:
            p = float(o.get('price', 0))
            q = float(str(o.get('quantity', 1)).replace('kg', '').replace(' ', '')) # Handle cases like '50kg'
            total_revenue += (p * q)
        except:
            continue
    
    return jsonify({
        "name": session.get('user_name'),
        "total_products": len(my_products),
        "total_orders": len(my_orders),
        "avg_yield": round(avg_yield, 2),
        "revenue": round(total_revenue, 2),
        "soil_health": 82 # Static for now
    })

# Admin Route
@auth_bp.route('/admin_stats')
def admin_stats():
    if session.get('role') != 'admin':
        return jsonify({"error": "Forbidden"}), 403
        
    users = read_json(USERS_FILE)
    products = read_json(PRODUCTS_FILE)
    orders = read_json(ORDERS_FILE)
    
    return jsonify({
        "total_farmers": len([u for u in users if u.get('role') == 'farmer']),
        "total_products": len(products),
        "platform_revenue": 500000 
    })
