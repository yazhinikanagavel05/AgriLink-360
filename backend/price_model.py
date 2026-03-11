import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
import joblib
import os

def generate_price_dataset():
    crops = ['rice', 'maize', 'wheat', 'jute', 'cotton']
    months = list(range(1, 13))
    levels = ['Low', 'Medium', 'High']
    
    data = []
    for _ in range(100):
        crop = np.random.choice(crops)
        month = np.random.choice(months)
        supply = np.random.choice(levels)
        demand = np.random.choice(levels)
        
        # Simple formula for synthetic price
        base_price = 40
        if supply == 'High': base_price -= 10
        if supply == 'Low': base_price += 10
        if demand == 'High': base_price += 15
        if demand == 'Low': base_price -= 5
        
        price = base_price + np.random.uniform(-5, 5)
        
        data.append([crop, month, supply, demand, price])
        
    df = pd.DataFrame(data, columns=['crop', 'month', 'supply', 'demand', 'price'])
    
    os.makedirs('backend/data', exist_ok=True)
    df.to_csv('backend/data/price_dataset.csv', index=False)
    return df

def train_price_model():
    if not os.path.exists('backend/data/price_dataset.csv'):
        df = generate_price_dataset()
    else:
        df = pd.read_csv('backend/data/price_dataset.csv')
    
    # Preprocess
    df = pd.get_dummies(df, columns=['crop', 'supply', 'demand'])
    
    X = df.drop('price', axis=1)
    y = df['price']
    
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X, y)
    
    os.makedirs('backend/models', exist_ok=True)
    joblib.dump(model, 'backend/models/price_model.pkl')
    joblib.dump(X.columns.tolist(), 'backend/models/price_features.pkl')
    print("Price model trained and saved.")

if __name__ == "__main__":
    train_price_model()
