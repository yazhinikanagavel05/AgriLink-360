from flask import Flask, request, jsonify, session
from flask_cors import CORS
import pickle
import os
import numpy as np
from marketplace_routes import marketplace_bp
from auth_routes import auth_bp
from customer_routes import customer_bp
from decorators import login_required
from disease_model import predict_leaf_disease
from werkzeug.utils import secure_filename
import joblib
import pandas as pd
from weather_service import get_weather_data, get_advisory, get_weather_by_loc

app = Flask(__name__, 
            static_folder='../frontend', 
            static_url_path='/')
CORS(app)
app.secret_key = 'agrilink_secret_key_2024'

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/')
def index():
    return app.send_static_file('index.html')

# Load ML models
MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models')

# 1. Crop Recommendation Model
RECOM_MODEL_PATH = os.path.join(MODEL_DIR, 'crop_recommendation_model.pkl')
recom_model = None
if os.path.exists(RECOM_MODEL_PATH):
    with open(RECOM_MODEL_PATH, 'rb') as f:
        recom_model = pickle.load(f)

# 2. Yield Prediction Model
YIELD_MODEL_PATH = os.path.join(MODEL_DIR, 'yield_model.pkl')
YIELD_FEAT_PATH = os.path.join(MODEL_DIR, 'yield_features.pkl')
yield_model = None
yield_features = None
if os.path.exists(YIELD_MODEL_PATH):
    yield_model = joblib.load(YIELD_MODEL_PATH)
    yield_features = joblib.load(YIELD_FEAT_PATH)

# 3. Price Prediction Model
PRICE_MODEL_PATH = os.path.join(MODEL_DIR, 'price_model.pkl')
PRICE_FEAT_PATH = os.path.join(MODEL_DIR, 'price_features.pkl')
price_model = None
price_features = None
if os.path.exists(PRICE_MODEL_PATH):
    price_model = joblib.load(PRICE_MODEL_PATH)
    price_features = joblib.load(PRICE_FEAT_PATH)

# Register blueprints
app.register_blueprint(marketplace_bp, url_prefix='/api/marketplace')
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(customer_bp, url_prefix='/api/customer')

@app.route('/api/weather_by_loc', methods=['GET'])
def get_loc_weather():
    lat = request.args.get('lat')
    lon = request.args.get('lon')
    if not lat or not lon:
        return jsonify({"error": "Latitude and Longitude required"}), 400
    
    return jsonify(get_weather_by_loc(lat, lon))

@app.route('/api/predict_crop', methods=['POST'])
def predict_crop():
    if not recom_model:
        return jsonify({"error": "Recommendation model not trained."}), 500
    
    data = request.json
    try:
        # Create a dataframe for the pipeline
        input_data = pd.DataFrame([{
            'soil_type': data.get('soil_type', 'alluvial'),
            'N': float(data.get('N', 0)),
            'P': float(data.get('P', 0)),
            'K': float(data.get('K', 0)),
            'ph': float(data.get('ph', 6.5)),
            'temperature': float(data.get('temperature', 25)),
            'humidity': float(data.get('humidity', 70)),
            'rainfall': float(data.get('rainfall', 100)),
            'month': data.get('month', 'January'),
            'climate': data.get('climate', 'Normal')
        }])
        
        prediction = recom_model.predict(input_data)[0]
        
        # Build reason string
        reason = f"Based on {data.get('climate', 'Normal')} climate, {data.get('rainfall', 100)}mm rainfall level, and {data.get('month', 'January')} sowing month, {prediction} is the most suitable crop."
        
        # Output as required
        advice = {
            "recommended_crop": prediction.capitalize(),
            "reason": reason,
            "manure_amount": "50-70 kg per acre",
            "manure_interval": "Every 15-20 days",
            "ph_suggestion": "Soil is slightly acidic. Add lime to increase pH." if float(data.get('ph', 6.5)) < 6.0 else ("Soil is alkaline. Add gypsum." if float(data.get('ph', 6.5)) > 7.5 else "Soil pH is optimal."),
            "sustainability_tips": [
                "Practice crop rotation to maintain soil health.",
                "Use organic mulch to conserve moisture.",
                "Implement drip irrigation for water efficiency."
            ],
            "yield_estimation": "Estimated yield: 15-20 quintals per acre",
            "price_suggestion": f"Suggested local market price for {prediction}: ₹2000 - ₹3500 per quintal"
        }
        
        return jsonify(advice)
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/disease', methods=['POST'])
def disease_suggestion():
    # Rule-based endpoint for symptom selection from crop_advisor.html
    symptoms = request.json.get('symptoms', '').lower()
    
    disease_map = {
        'yellow spots': {
            'disease': 'Leaf Spot / Blight',
            'treatment': 'Apply copper-based fungicides. Remove and destroy infected leaves. Improve air circulation around plants.'
        },
        'white powder': {
            'disease': 'Powdery Mildew',
            'treatment': 'Apply sulfur or potassium bicarbonate sprays. Ensure good spacing between plants. Avoid overhead watering.'
        },
        'wilting': {
            'disease': 'Fusarium Wilt / Root Rot',
            'treatment': 'Remove infected plants. Avoid overwatering and ensure good soil drainage. Treat soil with bio-fungicides like Trichoderma.'
        },
        'brown leaves': {
            'disease': 'Late Blight',
            'treatment': 'Use chlorothalonil or copper sprays immediately. Keep foliage dry. Destroy severely infected plants.'
        }
    }
    
    result = disease_map.get(symptoms, {"disease": "Unknown", "treatment": "Consult a local agricultural expert. Please ensure you select a valid symptom."})
    return jsonify(result)

@app.route('/api/predict_disease', methods=['POST'])
def predict_disease():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    if file:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Call the ML model logic
        result = predict_leaf_disease(filepath)
        return jsonify(result)

# --- NEW ENHANCEMENTS ---

@app.route('/api/predict_yield', methods=['POST'])
@login_required
def predict_yield():
    if not yield_model:
        return jsonify({"error": "Yield model not trained."}), 500
    
    data = request.json
    try:
        user_id = session.get('user_id')
        input_dict = {
            'area': float(data.get('area', 1)),
            'N': float(data.get('N', 50)),
            'P': float(data.get('P', 50)),
            'K': float(data.get('K', 50)),
            'moisture': float(data.get('moisture', 50)),
            'temperature': float(data.get('temperature', 25))
        }
        
        # ... encoding logic ...
        for col in yield_features:
            if col.startswith('crop_') or col.startswith('soil_'):
                input_dict[col] = 1 if col == f"crop_{data.get('crop', '')}" or col == f"soil_{data.get('soil', '')}" else 0
        
        X_input = pd.DataFrame([input_dict])[yield_features]
        prediction = yield_model.predict(X_input)[0]
        
        revenue = prediction * 25000 
        profit = revenue * 0.4        
        
        # Save record for the farmer
        from auth_routes import read_json, write_json, YIELD_FILE
        from datetime import datetime
        records = read_json(YIELD_FILE)
        records.append({
            "farmer_id": user_id,
            "predicted_yield": round(prediction, 2),
            "date": datetime.now().strftime("%Y-%m-%d")
        })
        write_json(YIELD_FILE, records)
        
        return jsonify({
            "predicted_yield_tons": round(prediction, 2),
            "expected_revenue": round(revenue, 2),
            "profit_estimate": round(profit, 2)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/predict_price', methods=['POST'])
@login_required
def predict_price():
    if not price_model:
        return jsonify({"error": "Price model not trained."}), 500
    
    data = request.json
    try:
        input_dict = {'month': int(data.get('month', 1))}
        
        # Add encoded columns
        for col in price_features:
            if col.startswith('crop_') or col.startswith('supply_') or col.startswith('demand_'):
                match_val = data.get(col.split('_')[0], '')
                input_dict[col] = 1 if col == f"{col.split('_')[0]}_{match_val}" else 0
        
        X_input = pd.DataFrame([input_dict])[price_features]
        prediction = price_model.predict(X_input)[0]
        
        suggestion = "💰 Sell Now" if prediction > 45 else "⏳ Hold for 1-2 weeks"
        
        return jsonify({
            "predicted_price": round(prediction, 2),
            "suggestion": suggestion,
            "trend": [round(prediction + np.random.uniform(-3, 3), 2) for _ in range(7)]
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/weather', methods=['GET'])
def weather():
    location = request.args.get('location', 'Mumbai')
    weather_data = get_weather_data(location)
    advisories = get_advisory(weather_data)
    return jsonify({
        "data": weather_data,
        "advisories": advisories
    })

@app.route('/api/analytics_summary', methods=['GET'])
def analytics_summary():
    # In a real app, this would query the local DB
    from marketplace_routes import read_json, PRODUCTS_FILE, ORDERS_FILE
    products = read_json(PRODUCTS_FILE)
    orders = read_json(ORDERS_FILE)
    
    return jsonify({
        "total_products": len(products),
        "total_orders": len(orders),
        "avg_yield": 3.4,
        "avg_price": 42.5,
        "revenue_this_month": len(orders) * 1200 # Simplified
    })

if __name__ == "__main__":
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)
