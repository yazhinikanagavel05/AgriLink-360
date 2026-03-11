try:
    import tensorflow as tf
    from tensorflow.keras.preprocessing import image
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False
    print("TensorFlow not found. Running Disease AI in Simulation Mode.")

import numpy as np
import os

# Disease Information Database
DISEASE_INFO = {
    "Tomato Leaf Blight": {
        "description": "Caused by the fungus Phytophthora infestans, appearing as large, irregularly shaped water-soaked patches on leaves.",
        "treatment": "Apply fungicides containing chlorothalonil or copper. Remove and destroy infected plant debris.",
        "prevention": "Ensure good air circulation, avoid overhead watering, and practice crop rotation."
    },
    "Tomato Early Blight": {
        "description": "Characterized by small, dark spots with concentric rings (target-like appearance) on older leaves.",
        "treatment": "Use fungicides like Mancozeb. Pull out heavily infected plants to prevent spread.",
        "prevention": "Stake plants to keep leaves off the ground and use mulch to prevent soil splashing."
    },
    "Potato Late Blight": {
        "description": "A devastating disease that causes rapid browning and wilting of leaves, especially in cool, wet weather.",
        "treatment": "Immediate application of specific late blight fungicides. Harvest tubers carefully.",
        "prevention": "Plant resistant varieties and use certified disease-free seed potatoes."
    },
    "Healthy Leaf": {
        "description": "The leaf shows no signs of disease. It is vibrant and well-nourished.",
        "treatment": "No treatment required. Continue regular maintenance.",
        "prevention": "Maintain consistent watering and fertilization schedules."
    },
    "Bacterial Spot": {
        "description": "Small, water-soaked spots on leaves that eventually turn brown and lead to leaf drop.",
        "treatment": "Copper-based bactericides can help limit the spread.",
        "prevention": "Use pathogen-free seeds and avoid working in the field when plants are wet."
    }
}

CLASS_NAMES = list(DISEASE_INFO.keys())

# Load the model globally to avoid repeated loading
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'model', 'plant_disease_model.h5')
model = None

if TF_AVAILABLE and os.path.exists(MODEL_PATH):
    try:
        model = tf.keras.models.load_model(MODEL_PATH)
        print("Disease model loaded successfully.")
    except Exception as e:
        print(f"Error loading model: {e}")

def predict_leaf_disease(img_path):
    if not TF_AVAILABLE or model is None:
        # Fallback for demonstration if model isn't trained or TF is missing
        import random
        import time
        time.sleep(1.5) # Simulate processing time
        disease = random.choice(CLASS_NAMES)
        return {
            "disease": disease,
            "confidence": "85% (Simulation)",
            **DISEASE_INFO[disease]
        }
    
    try:
        # Preprocess the image
        img = image.load_img(img_path, target_size=(224, 224))
        img_array = image.img_to_array(img)
        img_array = np.expand_dims(img_array, axis=0)
        img_array /= 255.0  # Normalize pixel values
        
        # Predict
        predictions = model.predict(img_array)
        top_idx = np.argmax(predictions[0])
        confidence = float(predictions[0][top_idx])
        disease = CLASS_NAMES[top_idx]
        
        return {
            "disease": disease,
            "confidence": f"{int(confidence * 100)}%",
            **DISEASE_INFO[disease]
        }
    except Exception as e:
        return {"error": str(e)}
