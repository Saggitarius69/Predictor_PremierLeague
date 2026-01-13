"""
Test Flask app model loading functionality
Quick test to ensure Flask app can load and use models
"""

import sys
sys.path.append('utils')

from flask import Flask
import joblib
import numpy as np
import pandas as pd

def test_flask_model_loading():
    """Test that Flask app can load models correctly"""
    print("Testing Flask app model loading...")
    
    try:
        # Load models like the Flask app does
        models = {}
        models['Logistic Regression'] = joblib.load('models/logistic_regression_model.pkl')
        models['SVM'] = joblib.load('models/svm_model.pkl')
        models['Random Forest'] = joblib.load('models/random_forest_model.pkl')
        
        # Load preprocessor
        preprocessor = joblib.load('models/preprocessor.pkl')
        feature_names = preprocessor.get_feature_names()
        
        print("✓ All models loaded successfully for Flask app")
        print(f"✓ Feature names available: {len(feature_names)} features")
        print(f"✓ Models available: {list(models.keys())}")
        
        # Test a quick prediction
        sample_data = pd.read_csv('data/enhanced_sample_data.csv').head(1)
        X_test = preprocessor.transform_new_data(sample_data)
        
        # Test prediction with best model
        best_model = models['Logistic Regression']  # From training results
        prediction = best_model.predict(X_test)[0]
        probabilities = best_model.predict_proba(X_test)[0]
        
        target_mapping = preprocessor.get_target_mapping()
        reverse_mapping = {v: k for k, v in target_mapping.items()}
        
        # Handle numpy int64 conversion
        prediction_key = int(prediction) if hasattr(prediction, 'item') else prediction
        predicted_class = reverse_mapping.get(prediction_key, f"Unknown ({prediction})")
        confidence = max(probabilities) * 100
        
        print(f"✓ Test prediction successful: {predicted_class} ({confidence:.1f}% confidence)")
        
        return True
        
    except Exception as e:
        print(f"❌ Flask model loading test failed: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_flask_model_loading()
    if success:
        print("\n🎉 Flask app model loading test passed!")
        print("   The Flask application should be able to load models correctly.")
    else:
        print("\n⚠ Flask app model loading test failed!")
        print("   Please check the error messages above.")