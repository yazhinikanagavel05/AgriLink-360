import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
import joblib
import os

def generate_yield_dataset():
    crops = ['rice', 'maize', 'wheat', 'jute', 'cotton']
    soil_types = ['alluvial', 'black', 'red', 'sandy']
    
    data = []
    for _ in range(100):
        crop = np.random.choice(crops)
        soil = np.random.choice(soil_types)
        area = np.random.uniform(1, 10)
        N = np.random.uniform(0, 140)
        P = np.random.uniform(5, 145)
        K = np.random.uniform(5, 205)
        moisture = np.random.uniform(20, 100)
        temp = np.random.uniform(15, 40)
        
        # Simple formula for synthetic yield
        yield_tons = (N*0.01 + P*0.01 + K*0.01 + moisture*0.02 + area*0.5) * (1 - abs(temp-25)*0.02)
        
        data.append([crop, soil, area, N, P, K, moisture, temp, yield_tons])
        
    df = pd.DataFrame(data, columns=['crop', 'soil', 'area', 'N', 'P', 'K', 'moisture', 'temperature', 'yield_tons'])
    
    os.makedirs('backend/data', exist_ok=True)
    df.to_csv('backend/data/yield_dataset.csv', index=False)
    return df

def train_yield_model():
    if not os.path.exists('backend/data/yield_dataset.csv'):
        df = generate_yield_dataset()
    else:
        df = pd.read_csv('backend/data/yield_dataset.csv')
    
    # Preprocess
    df = pd.get_dummies(df, columns=['crop', 'soil'])
    
    X = df.drop('yield_tons', axis=1)
    y = df['yield_tons']
    
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X, y)
    
    os.makedirs('backend/models', exist_ok=True)
    joblib.dump(model, 'backend/models/yield_model.pkl')
    # Save the feature columns to ensure prediction consistency
    joblib.dump(X.columns.tolist(), 'backend/models/yield_features.pkl')
    print("Yield model trained and saved.")

if __name__ == "__main__":
    train_yield_model()
