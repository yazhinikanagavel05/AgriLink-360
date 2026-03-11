from flask import Blueprint, request, jsonify, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
import json
import os
import uuid

customer_bp = Blueprint('customer', __name__)

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
CUSTOMERS_FILE = os.path.join(DATA_DIR, 'customers.json')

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

@customer_bp.route('/customer_register', methods=['POST'])
def customer_register():
    data = request.json
    customers = read_json(CUSTOMERS_FILE)
    
    if any(c['email'] == data.get('email') for c in customers):
        return jsonify({"error": "Email already registered"}), 400
    
    new_customer = {
        "id": f"customer_{str(uuid.uuid4())[:8]}",
        "name": data.get('name'),
        "email": data.get('email'),
        "password_hash": generate_password_hash(data.get('password')),
        "role": "customer"
    }
    
    customers.append(new_customer)
    write_json(CUSTOMERS_FILE, customers)
    return jsonify({"message": "Registration successful!", "user_id": new_customer['id']}), 201

@customer_bp.route('/customer_login', methods=['POST'])
def customer_login():
    data = request.json
    customers = read_json(CUSTOMERS_FILE)
    
    customer = next((c for c in customers if c['email'] == data.get('email')), None)
    
    if customer and check_password_hash(customer['password_hash'], data.get('password')):
        session['user_id'] = customer['id']
        session['user_name'] = customer['name']
        session['role'] = customer.get('role', 'customer')
        return jsonify({
            "message": "Login successful!",
            "user": {
                "id": customer['id'],
                "name": customer['name'],
                "role": customer.get('role', 'customer')
            }
        }), 200
    
    return jsonify({"error": "Invalid email or password"}), 401

@customer_bp.route('/customer_logout')
def customer_logout():
    session.clear()
    return redirect('/customer_login.html')
