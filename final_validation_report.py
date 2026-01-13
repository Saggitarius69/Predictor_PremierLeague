"""
Final Validation Report for Premier League Match Prediction AI Application
Comprehensive check of all coursework requirements
"""

import os
import sys
import pandas as pd
import joblib
from datetime import datetime

# Add utils to path for imports
sys.path.append('utils')

def validate_coursework_requirements():
    """Validate all coursework requirements are met"""
    
    print("=" * 80)
    print("PREMIER LEAGUE MATCH PREDICTION AI - FINAL VALIDATION REPORT")
    print("=" * 80)
    print(f"Validation Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    validation_results = {
        'data_processing': False,
        'model_training': False,
        'web_interface': False,
        'api_endpoints': False,
        'visualizations': False,
        'reports': False,
        'jupyter_notebook': False,
        'error_handling': False,
        'deployment_ready': False
    }
    
    # 1. Data Processing and Feature Engineering
    print("1. DATA PROCESSING AND FEATURE ENGINEERING")
    print("-" * 50)
    
    try:
        # Check if preprocessor exists and works
        preprocessor = joblib.load('models/preprocessor.pkl')
        feature_names = preprocessor.get_feature_names()
        
        print(f"   ✓ Preprocessor loaded successfully")
        print(f"   ✓ Feature count: {len(feature_names)}")
        print(f"   ✓ Features: {', '.join(feature_names[:5])}...")
        
        # Test with sample data
        sample_data = pd.read_csv('data/enhanced_sample_data.csv').head(3)
        processed_data = preprocessor.transform_new_data(sample_data)
        
        print(f"   ✓ Data preprocessing works: {processed_data.shape}")
        validation_results['data_processing'] = True
        
    except Exception as e:
        print(f"   ❌ Data processing failed: {str(e)}")
    
    # 2. Machine Learning Model Training
    print("\n2. MACHINE LEARNING MODEL TRAINING")
    print("-" * 50)
    
    required_models = ['Logistic Regression', 'SVM', 'Random Forest']
    models_loaded = 0
    
    try:
        for model_name in required_models:
            if model_name == 'Logistic Regression':
                model_path = 'models/logistic_regression_model.pkl'
            elif model_name == 'SVM':
                model_path = 'models/svm_model.pkl'
            else:
                model_path = 'models/random_forest_model.pkl'
            
            if os.path.exists(model_path):
                model = joblib.load(model_path)
                print(f"   ✓ {model_name} model loaded successfully")
                models_loaded += 1
            else:
                print(f"   ❌ {model_name} model not found")
        
        # Check training results
        if os.path.exists('models/training_results.pkl'):
            training_results = joblib.load('models/training_results.pkl')
            print(f"   ✓ Training results available for {len(training_results)} models")
            
            # Check if all required metrics are present
            for model_name, results in training_results.items():
                metrics = ['accuracy', 'precision', 'recall', 'f1_score']
                has_all_metrics = all(metric in results for metric in metrics)
                if has_all_metrics:
                    print(f"   ✓ {model_name}: All evaluation metrics present")
                else:
                    print(f"   ❌ {model_name}: Missing evaluation metrics")
        
        if models_loaded == 3:
            validation_results['model_training'] = True
            
    except Exception as e:
        print(f"   ❌ Model training validation failed: {str(e)}")
    
    # 3. Web Interface
    print("\n3. WEB INTERFACE")
    print("-" * 50)
    
    web_files = {
        'templates/index.html': 'Home page template',
        'templates/predict.html': 'Prediction page template',
        'templates/results.html': 'Results page template',
        'templates/about.html': 'About page template',
        'templates/404.html': 'Error page template',
        'templates/500.html': 'Server error template',
        'static/css/style.css': 'CSS styling',
        'static/js/main.js': 'JavaScript functionality'
    }
    
    web_files_exist = 0
    for filepath, description in web_files.items():
        if os.path.exists(filepath):
            print(f"   ✓ {description}: {filepath}")
            web_files_exist += 1
        else:
            print(f"   ❌ {description}: {filepath} - NOT FOUND")
    
    if web_files_exist == len(web_files):
        validation_results['web_interface'] = True
    
    # 4. API Endpoints (check Flask app structure)
    print("\n4. API ENDPOINTS")
    print("-" * 50)
    
    if os.path.exists('app.py'):
        with open('app.py', 'r', encoding='utf-8') as f:
            app_content = f.read()
            
        api_endpoints = [
            '/api/health',
            '/api/models',
            '/api/predict',
            '/api/batch-predict'
        ]
        
        endpoints_found = 0
        for endpoint in api_endpoints:
            if endpoint in app_content:
                print(f"   ✓ {endpoint} endpoint implemented")
                endpoints_found += 1
            else:
                print(f"   ❌ {endpoint} endpoint not found")
        
        if endpoints_found == len(api_endpoints):
            validation_results['api_endpoints'] = True
    else:
        print("   ❌ Flask app (app.py) not found")
    
    # 5. Visualizations
    print("\n5. VISUALIZATIONS")
    print("-" * 50)
    
    required_visualizations = [
        'visualizations/confusion_matrix_logistic_regression.png',
        'visualizations/confusion_matrix_svm.png',
        'visualizations/confusion_matrix_random_forest.png',
        'visualizations/confusion_matrices_combined.png',
        'visualizations/model_comparison_metrics.png',
        'visualizations/feature_importance_random_forest.png'
    ]
    
    viz_count = 0
    for viz_file in required_visualizations:
        if os.path.exists(viz_file):
            file_size = os.path.getsize(viz_file)
            print(f"   ✓ {os.path.basename(viz_file)} ({file_size} bytes)")
            viz_count += 1
        else:
            print(f"   ❌ {os.path.basename(viz_file)} - NOT FOUND")
    
    if viz_count == len(required_visualizations):
        validation_results['visualizations'] = True
    
    # 6. Reports
    print("\n6. REPORTS")
    print("-" * 50)
    
    required_reports = [
        'reports/classification_report_logistic_regression.txt',
        'reports/classification_report_svm.txt',
        'reports/classification_report_random_forest.txt',
        'reports/model_comparison_summary.txt'
    ]
    
    report_count = 0
    for report_file in required_reports:
        if os.path.exists(report_file):
            file_size = os.path.getsize(report_file)
            print(f"   ✓ {os.path.basename(report_file)} ({file_size} bytes)")
            report_count += 1
        else:
            print(f"   ❌ {os.path.basename(report_file)} - NOT FOUND")
    
    if report_count == len(required_reports):
        validation_results['reports'] = True
    
    # 7. Jupyter Notebook
    print("\n7. JUPYTER NOTEBOOK")
    print("-" * 50)
    
    if os.path.exists('notebooks/exploration.ipynb'):
        file_size = os.path.getsize('notebooks/exploration.ipynb')
        print(f"   ✓ Data exploration notebook exists ({file_size} bytes)")
        
        # Check if notebook has content
        if file_size > 1000:  # Basic size check
            print("   ✓ Notebook appears to have substantial content")
            validation_results['jupyter_notebook'] = True
        else:
            print("   ❌ Notebook appears to be empty or minimal")
    else:
        print("   ❌ Jupyter notebook not found")
    
    # 8. Error Handling
    print("\n8. ERROR HANDLING")
    print("-" * 50)
    
    error_handling_files = [
        'templates/404.html',
        'templates/500.html',
        'logs/errors.log'
    ]
    
    error_files_exist = 0
    for error_file in error_handling_files:
        if os.path.exists(error_file):
            print(f"   ✓ {error_file} exists")
            error_files_exist += 1
        else:
            print(f"   ❌ {error_file} not found")
    
    # Check if Flask app has error handling
    if os.path.exists('app.py'):
        with open('app.py', 'r', encoding='utf-8') as f:
            app_content = f.read()
        
        error_handling_patterns = [
            '@app.errorhandler(404)',
            '@app.errorhandler(500)',
            'try:',
            'except:'
        ]
        
        error_handling_found = sum(1 for pattern in error_handling_patterns if pattern in app_content)
        print(f"   ✓ Error handling patterns found: {error_handling_found}/{len(error_handling_patterns)}")
        
        if error_files_exist >= 2 and error_handling_found >= 3:
            validation_results['error_handling'] = True
    
    # 9. Deployment Readiness
    print("\n9. DEPLOYMENT READINESS")
    print("-" * 50)
    
    deployment_files = [
        'requirements.txt',
        'config.py',
        'gunicorn.conf.py'
    ]
    
    deployment_count = 0
    for deploy_file in deployment_files:
        if os.path.exists(deploy_file):
            print(f"   ✓ {deploy_file} exists")
            deployment_count += 1
        else:
            print(f"   ❌ {deploy_file} not found")
    
    if deployment_count >= 2:  # At least requirements.txt and config.py
        validation_results['deployment_ready'] = True
    
    # Final Summary
    print("\n" + "=" * 80)
    print("VALIDATION SUMMARY")
    print("=" * 80)
    
    total_requirements = len(validation_results)
    passed_requirements = sum(validation_results.values())
    
    for requirement, passed in validation_results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"   {requirement.replace('_', ' ').title()}: {status}")
    
    print(f"\nOVERALL SCORE: {passed_requirements}/{total_requirements} ({passed_requirements/total_requirements*100:.1f}%)")
    
    if passed_requirements == total_requirements:
        print("\n🎉 ALL COURSEWORK REQUIREMENTS MET!")
        print("   The Premier League Match Prediction AI application is complete")
        print("   and ready for academic submission.")
    elif passed_requirements >= total_requirements * 0.8:
        print("\n✅ MOST COURSEWORK REQUIREMENTS MET!")
        print("   The application is substantially complete with minor issues.")
    else:
        print("\n⚠️  SOME COURSEWORK REQUIREMENTS NOT MET!")
        print("   Please address the failed requirements above.")
    
    print("\n" + "=" * 80)
    print("COURSEWORK DELIVERABLES CHECKLIST")
    print("=" * 80)
    
    deliverables = [
        ("✅" if validation_results['model_training'] else "❌", "Three ML algorithms implemented (Logistic Regression, SVM, Random Forest)"),
        ("✅" if validation_results['data_processing'] else "❌", "Data preprocessing and feature engineering pipeline"),
        ("✅" if validation_results['visualizations'] else "❌", "Model evaluation visualizations (confusion matrices, comparisons)"),
        ("✅" if validation_results['reports'] else "❌", "Detailed classification reports for all models"),
        ("✅" if validation_results['web_interface'] else "❌", "Web-based user interface for predictions"),
        ("✅" if validation_results['api_endpoints'] else "❌", "RESTful API endpoints for integration"),
        ("✅" if validation_results['jupyter_notebook'] else "❌", "Jupyter notebook with data exploration and analysis"),
        ("✅" if validation_results['error_handling'] else "❌", "Comprehensive error handling and logging"),
        ("✅" if validation_results['deployment_ready'] else "❌", "Production-ready deployment configuration")
    ]
    
    for status, description in deliverables:
        print(f"   {status} {description}")
    
    return validation_results

if __name__ == "__main__":
    results = validate_coursework_requirements()
    
    # Generate a simple report file
    with open('validation_report.txt', 'w') as f:
        f.write(f"Premier League Match Prediction AI - Validation Report\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        total = len(results)
        passed = sum(results.values())
        
        f.write(f"Overall Score: {passed}/{total} ({passed/total*100:.1f}%)\n\n")
        
        for requirement, status in results.items():
            f.write(f"{requirement.replace('_', ' ').title()}: {'PASS' if status else 'FAIL'}\n")
    
    print(f"\n📄 Validation report saved to: validation_report.txt")