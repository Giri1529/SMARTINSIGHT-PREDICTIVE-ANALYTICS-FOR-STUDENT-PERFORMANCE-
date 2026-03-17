import sys
import os
import pandas as pd
import numpy as np
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

# Add project root to path
sys.path.append(os.getcwd())

from src.utils import load_object
from src.config import MODEL_PATH, PREPROCESSOR_PATH, ARTIFACTS_DIR

def calculate_metrics():
    print("Loading model and preprocessor...")
    try:
        model = load_object(file_path=MODEL_PATH)
        preprocessor = load_object(file_path=PREPROCESSOR_PATH)
    except Exception as e:
        print(f"Error loading model/preprocessor: {e}")
        return

    print("Loading test data...")
    test_data_path = os.path.join(ARTIFACTS_DIR, 'test.csv')
    try:
        df = pd.read_csv(test_data_path)
    except Exception as e:
        print(f"Error loading test data: {e}")
        return

    # Check columns
    print(f"Columns in test data: {df.columns.tolist()}")

    # Separate target and features
    if 'math_score' not in df.columns:
        print("Error: 'math_score' column not found in test data.")
        return

    y_true = df['math_score']
    
    # Features (remove math_score)
    X = df.drop(columns=['math_score'])
    
    # Preprocess
    print("Preprocessing data...")
    try:
        X_scaled = preprocessor.transform(X)
    except Exception as e:
        print(f"Error in preprocessing: {e}")
        return

    # Predict
    print("Making predictions...")
    try:
        y_pred = model.predict(X_scaled)
    except Exception as e:
        print(f"Error in prediction: {e}")
        return

    # Calculate metrics
    r2 = r2_score(y_true, y_pred)
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))

    print("\n" + "="*30)
    print("MODEL PERFORMANCE METRICS")
    print("="*30)
    print(f"Accuracy (R2 Score): {r2:.4f} ({r2*100:.2f}%)")
    print(f"Mean Absolute Error: {mae:.4f}")
    print(f"Root Mean Squared Error: {rmse:.4f}")
    print("="*30)

if __name__ == "__main__":
    calculate_metrics()
