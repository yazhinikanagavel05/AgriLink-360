import numpy as np
import pandas as pd
import pickle
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

def train_model():
    # 1. Generate Synthetic Dataset
    np.random.seed(42)
    crops = ['rice', 'maize', 'jute', 'cotton', 'wheat', 'apple', 'banana', 'mango']
    soil_types = ['alluvial', 'black', 'red', 'sandy']
    months = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
    climates = ['Humid', 'Rainy', 'Dry', 'Normal']
    
    n_samples = 400
    
    data = {
        'soil_type': np.random.choice(soil_types, n_samples),
        'N': np.random.randint(0, 140, n_samples),
        'P': np.random.randint(5, 145, n_samples),
        'K': np.random.randint(5, 205, n_samples),
        'temperature': np.random.uniform(10.0, 45.0, n_samples),
        'humidity': np.random.uniform(20.0, 95.0, n_samples),
        'ph': np.random.uniform(4.0, 9.0, n_samples),
        'rainfall': np.random.uniform(20.0, 300.0, n_samples),
        'month': np.random.choice(months, n_samples),
        'climate': np.random.choice(climates, n_samples),
        'label': np.random.choice(crops, n_samples)
    }
    
    # Simple correlation logic to make synthetic data a little better
    # High rainfall -> rice, jute. High temp -> cotton. Cooler -> wheat.
    for i in range(n_samples):
        if data['rainfall'][i] > 180 and data['temperature'][i] > 25:
            data['label'][i] = np.random.choice(['rice', 'jute'])
            data['climate'][i] = 'Rainy'
        elif data['temperature'][i] > 30 and data['humidity'][i] < 45:
            data['label'][i] = 'cotton'
            data['climate'][i] = 'Dry'
        elif data['temperature'][i] < 20 and data['soil_type'][i] == 'alluvial':
            data['label'][i] = 'wheat'
            
    df = pd.DataFrame(data)
    
    # Features and Target
    X = df[['soil_type', 'N', 'P', 'K', 'ph', 'temperature', 'humidity', 'rainfall', 'month', 'climate']]
    y = df['label']
    
    # 2. Build Pipeline (Categorical + Numeric + Model)
    categorical_features = ['soil_type', 'month', 'climate']
    numeric_features = ['N', 'P', 'K', 'ph', 'temperature', 'humidity', 'rainfall']
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_features),
            ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features)
        ])
    
    # Append classifier to preprocessing pipeline.
    # Now we have a full prediction pipeline.
    clf = Pipeline(steps=[('preprocessor', preprocessor),
                          ('classifier', RandomForestClassifier(n_estimators=100, random_state=42))])
    
    # Train-test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train the pipeline
    clf.fit(X_train, y_train)
    
    # Save the pipeline as the model (so it handles encoding inherently in predicting)
    model_dir = os.path.join(os.path.dirname(__file__), 'models')
    if not os.path.exists(model_dir):
        os.makedirs(model_dir)
        
    model_path = os.path.join(model_dir, 'crop_recommendation_model.pkl')
    with open(model_path, 'wb') as f:
        pickle.dump(clf, f)
    
    print(f"Pipeline model trained and saved to {model_path} with {(clf.score(X_test, y_test)*100):.2f}% test accuracy on synthetic data.")

if __name__ == "__main__":
    train_model()
