"""
Test model loading and prediction functionality
Verifies that saved models can be loaded and used for predictions
"""

import joblib
import numpy as np
import pandas as pd
import os
import sys
from datetime import datetime

# Add utils to path for imports
sys.path.append('utils')
from preprocessing import FootballDataPreprocessor

def test_model_loading_and_prediction():
    """
    Test model loading and prediction functionality
    Implements Requirements 8.2 and 8.3: Model loading verification and prediction testing
    """
    print("="*60)
    print("MODEL LOADING AND PREDICTION TEST")
    print("="*60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Step 1: Verify model files exist
    print("\nStep 1: Verifying model files...")
    
    model_files = {
        'Logistic Regression': 'models/logistic_regression_model.pkl',
        'SVM': 'models/svm_model.pkl',
        'Random Forest': 'models/random_forest_model.pkl',
        'Preprocessor': 'models/preprocessor.pkl'
    }
    
    missing_files = []
    for name, filepath in model_files.items():
        if os.path.exists(filepath):
            print(f"  ✓ {name}: {filepath}")
        else:
            missing_files.append(filepath)
            print(f"  ❌ {name}: {filepath} - NOT FOUND")
    
    if missing_files:
        print(f"\n❌ Missing files: {missing_files}")
        return False
    
    # Step 2: Load models and preprocessor
    print("\nStep 2: Loading models and preprocessor...")
    
    try:
        models = {}
        for name, filepath in model_files.items():
            if name != 'Preprocessor':
                models[name] = joblib.load(filepath)
                print(f"  ✓ Loaded {name}")
        
        preprocessor = joblib.load(model_files['Preprocessor'])
        print(f"  ✓ Loaded preprocessor")
        
    except Exception as e:
        print(f"❌ Error loading models: {str(e)}")
        return False
    
    # Step 3: Load training metadata
    print("\nStep 3: Loading training metadata...")
    
    try:
        metadata = joblib.load('models/training_metadata.pkl')
        training_results = joblib.load('models/training_results.pkl')
        
        print(f"  ✓ Training timestamp: {metadata['timestamp']}")
        print(f"  ✓ Best model: {metadata['best_model']}")
        print(f"  ✓ Feature count: {metadata['feature_count']}")
        print(f"  ✓ Available models: {metadata['model_names']}")
        
    except Exception as e:
        print(f"❌ Error loading metadata: {str(e)}")
        return False
    
    # Step 4: Test predictions with sample data
    print("\nStep 4: Testing predictions with sample data...")
    
    try:
        # Load some sample data for testing
        sample_data = pd.read_csv('data/enhanced_sample_data.csv')
        print(f"  ✓ Loaded sample data: {sample_data.shape}")
        
        # Take first 5 rows for testing
        test_sample = sample_data.head(5).copy()
        
        # Preprocess the test data
        X_test = preprocessor.transform_new_data(test_sample)
        print(f"  ✓ Preprocessed test data: {X_test.shape}")
        
    except Exception as e:
        print(f"❌ Error preprocessing test data: {str(e)}")
        return False
    
    # Step 5: Make predictions with all models
    print("\nStep 5: Making predictions with all models...")
    
    target_mapping = preprocessor.get_target_mapping()
    reverse_mapping = {v: k for k, v in target_mapping.items()}
    
    print(f"  Target mapping: {target_mapping}")
    
    predictions_summary = []
    
    for model_name, model in models.items():
        try:
            # Make predictions
            predictions = model.predict(X_test)
            probabilities = model.predict_proba(X_test)
            
            print(f"\n  {model_name} Predictions:")
            for i, (pred, prob) in enumerate(zip(predictions, probabilities)):
                predicted_class = reverse_mapping[pred]
                confidence = max(prob) * 100
                
                print(f"    Match {i+1}: {predicted_class} (confidence: {confidence:.1f}%)")
                
                # Store for summary
                predictions_summary.append({
                    'Model': model_name,
                    'Match': i+1,
                    'Prediction': predicted_class,
                    'Confidence': confidence
                })
            
            print(f"  ✓ {model_name} predictions completed successfully")
            
        except Exception as e:
            print(f"  ❌ Error with {model_name}: {str(e)}")
            return False
    
    # Step 6: Compare predictions across models
    print("\nStep 6: Comparing predictions across models...")
    
    predictions_df = pd.DataFrame(predictions_summary)
    
    for match_num in range(1, 6):
        match_preds = predictions_df[predictions_df['Match'] == match_num]
        print(f"\n  Match {match_num} predictions:")
        for _, row in match_preds.iterrows():
            print(f"    {row['Model']}: {row['Prediction']} ({row['Confidence']:.1f}%)")
    
    # Step 7: Test model information retrieval
    print("\nStep 7: Testing model information retrieval...")
    
    try:
        feature_names = preprocessor.get_feature_names()
        print(f"  ✓ Feature names: {len(feature_names)} features")
        print(f"    Features: {feature_names[:5]}..." if len(feature_names) > 5 else f"    Features: {feature_names}")
        
        # Test feature importance for Random Forest
        if 'Random Forest' in training_results:
            rf_results = training_results['Random Forest']
            if 'feature_importance' in rf_results:
                feature_importance = rf_results['feature_importance']
                print(f"  ✓ Feature importance available: {len(feature_importance)} features")
                print(f"    Top 3 features: {feature_importance.head(3)['Feature'].tolist()}")
        
    except Exception as e:
        print(f"❌ Error retrieving model information: {str(e)}")
        return False
    
    # Step 8: Test batch prediction functionality
    print("\nStep 8: Testing batch prediction functionality...")
    
    try:
        # Test with larger batch
        larger_sample = sample_data.head(10)
        X_batch = preprocessor.transform_new_data(larger_sample)
        
        # Test batch prediction with best model
        best_model_name = metadata['best_model']
        best_model = models[best_model_name]
        
        batch_predictions = best_model.predict(X_batch)
        batch_probabilities = best_model.predict_proba(X_batch)
        
        print(f"  ✓ Batch prediction with {best_model_name}:")
        print(f"    Processed {len(batch_predictions)} matches")
        
        # Summary of batch results
        batch_results = [reverse_mapping[pred] for pred in batch_predictions]
        result_counts = pd.Series(batch_results).value_counts()
        
        print(f"    Results distribution:")
        for result, count in result_counts.items():
            print(f"      {result}: {count} matches")
        
    except Exception as e:
        print(f"❌ Error in batch prediction: {str(e)}")
        return False
    
    # Step 9: Verify all outputs are generated
    print("\nStep 9: Verifying all outputs are generated...")
    
    expected_outputs = {
        'Visualizations': [
            'visualizations/confusion_matrix_logistic_regression.png',
            'visualizations/confusion_matrix_svm.png',
            'visualizations/confusion_matrix_random_forest.png',
            'visualizations/confusion_matrices_combined.png',
            'visualizations/model_comparison_metrics.png',
            'visualizations/feature_importance_random_forest.png'
        ],
        'Reports': [
            'reports/classification_report_logistic_regression.txt',
            'reports/classification_report_svm.txt',
            'reports/classification_report_random_forest.txt',
            'reports/model_comparison_summary.txt'
        ],
        'Models': [
            'models/logistic_regression_model.pkl',
            'models/svm_model.pkl',
            'models/random_forest_model.pkl',
            'models/preprocessor.pkl',
            'models/training_results.pkl',
            'models/training_metadata.pkl'
        ]
    }
    
    all_files_exist = True
    
    for category, files in expected_outputs.items():
        print(f"\n  {category}:")
        for filepath in files:
            if os.path.exists(filepath):
                file_size = os.path.getsize(filepath)
                print(f"    ✓ {filepath} ({file_size} bytes)")
            else:
                print(f"    ❌ {filepath} - NOT FOUND")
                all_files_exist = False
    
    # Final summary
    print("\n" + "="*60)
    if all_files_exist:
        print("✅ ALL TESTS PASSED - MODEL LOADING AND PREDICTION SUCCESSFUL")
    else:
        print("❌ SOME TESTS FAILED - MISSING OUTPUT FILES")
    print("="*60)
    
    print(f"Finished at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    return all_files_exist

if __name__ == "__main__":
    success = test_model_loading_and_prediction()
    
    if success:
        print("\n🎉 Training pipeline verification complete!")
        print("   All models are saved and working correctly.")
        print("   All visualizations and reports are generated.")
        print("   The system is ready for deployment.")
    else:
        print("\n⚠ Training pipeline verification failed!")
        print("   Please check the error messages above.")