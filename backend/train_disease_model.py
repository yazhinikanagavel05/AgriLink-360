import tensorflow as tf
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
from tensorflow.keras.models import Model
import os

def create_model(num_classes):
    # Load MobileNetV2 with pretrained weights
    base_model = MobileNetV2(weights='imagenet', include_top=False, input_shape=(224, 224, 3))
    
    # Freeze the base model layers
    base_model.trainable = False
    
    # Add custom layers
    x = base_model.output
    x = GlobalAveragePooling2D()(x)
    x = Dense(512, activation='relu')(x)
    x = Dropout(0.2)(x)
    predictions = Dense(num_classes, activation='softmax')(x)
    
    model = Model(inputs=base_model.input, outputs=predictions)
    
    model.compile(optimizer='adam', 
                  loss='categorical_crossentropy', 
                  metrics=['accuracy'])
    return model

def train_dummy_model():
    """
    This function creates and saves a model structure.
    In a real scenario, you would use ImageDataGenerator to load the PlantVillage dataset.
    """
    classes = [
        "Tomato Leaf Blight",
        "Tomato Early Blight",
        "Potato Late Blight",
        "Healthy Leaf",
        "Bacterial Spot"
    ]
    
    model = create_model(len(classes))
    
    model_dir = os.path.join(os.path.dirname(__file__), 'model')
    if not os.path.exists(model_dir):
        os.makedirs(model_dir)
        
    model_path = os.path.join(model_dir, 'plant_disease_model.h5')
    
    # Saving a basic version of the model for demonstration
    # In a full training pipeline, you would use model.fit() here
    print("Saving model to:", model_path)
    model.save(model_path)
    print("Model saved successfully. Note: This is an architectural model. Real training requires a dataset.")

if __name__ == "__main__":
    train_dummy_model()
