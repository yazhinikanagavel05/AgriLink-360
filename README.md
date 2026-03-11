# AgriLink 360 – From Soil to Sale 🌾

**AgriLink 360** is a comprehensive smart agriculture platform designed to support farmers throughout the cultivation lifecycle. From AI-driven crop recommendations based on soil analysis to a direct-to-consumer marketplace, we bridge the gap between "Soil" and "Sale".

## 🚀 Key Features
- **Smart Crop Advisor**: Uses a Machine Learning (Random Forest) model to recommend crops based on Nitrogen (N), Phosphorus (P), Potassium (K), pH, temperature, humidity, and rainfall.
- **Disease Suggestion Module**: Rule-based system to identify common crop diseases and suggest treatments.
- **Farmer-to-Consumer Marketplace**: Allows farmers to list products and consumers to buy directly.
- **Sustainability Insights**: Provides tips for sustainable farming and pH correction.
- **Admin Dashboard**: Real-time stats on products, orders, and market trends.

## 🛠️ Tech Stack
- **Frontend**: HTML5, CSS3 (Vanilla), JavaScript (Vanilla)
- **Backend**: Python Flask, Flask-CORS
- **Database**: Local JSON storage (`products.json`, `orders.json`)
- **Machine Learning**: Scikit-Learn (RandomForestClassifier)

## 📦 Project Structure
```
AgriLink360/
├── backend/
│   ├── app.py                 # Main Flask API
│   ├── crop_model.py          # ML Training Script
│   ├── marketplace_routes.py  # Marketplace logic
│   ├── data/                  # JSON storage
│   └── models/                # Saved ML models (.pkl)
├── frontend/
│   ├── index.html             # Landing Page
│   ├── crop_advisor.html      # Prediction Page
│   ├── ...                    # Other HTML pages
│   ├── css/style.css          # Modern UI Styles
│   └── js/script.js           # API Interactivity
└── README.md
```

## 🏁 Getting Started

### 1. Install Dependencies
Make sure you have Python installed. Run:
```bash
pip install -r requirements.txt
```

### 2. Train the ML Model
Before running the app, you must train the crop recommendation model:
```bash
python backend/crop_model.py
```

### 3. Run the Backend
Start the Flask server:
```bash
python backend/app.py
```
The backend will run at `http://localhost:5000`.

### 4. Open the Frontend
Simply open `frontend/index.html` in your browser.

## 📈 Future Enhancements
- Integration with IoT sensors for real-time soil monitoring.
- LLM-based farmer assistant for personalized advice.
- Mobile app conversion using Apache Cordova or React Native.
