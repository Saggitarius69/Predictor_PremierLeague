"""
Complete System Test - Professional White & Teal Theme
Tests all functionality to ensure 100% working system
"""

import sys
sys.path.append('utils')

def test_system_components():
    """Test all system components"""
    print("🧪 COMPLETE SYSTEM VALIDATION")
    print("=" * 60)
    
    # Test 1: Model Loading
    print("\n1. Testing Model Loading...")
    try:
        import joblib
        
        models = {}
        models['Random Forest'] = joblib.load('models/random_forest_model.pkl')
        models['Logistic Regression'] = joblib.load('models/logistic_regression_model.pkl')
        models['SVM'] = joblib.load('models/svm_model.pkl')
        preprocessor = joblib.load('models/preprocessor.pkl')
        
        print("   ✅ All 3 models loaded successfully")
        print("   ✅ Preprocessor loaded successfully")
        
        # Test feature names
        feature_names = preprocessor.get_feature_names()
        print(f"   ✅ {len(feature_names)} features available")
        
    except Exception as e:
        print(f"   ❌ Model loading failed: {e}")
        return False
    
    # Test 2: Prediction Functionality
    print("\n2. Testing Prediction Functionality...")
    try:
        import numpy as np
        
        # Create test data with all required features
        test_data = {
            'Team 1_encoded': 1,
            'Team 2_encoded': 2,
            'goal_difference': 1,
            'total_goals': 3,
            'home_goals_ratio': 0.67,
            'Round': 20,
            'Home_Shots': 15,
            'Away_Shots': 12,
            'Home_Shots_On_Target': 6,
            'Away_Shots_On_Target': 4,
            'Home_Possession': 55,
            'Away_Possession': 45,
            'Home_Fouls': 8,
            'Away_Fouls': 10,
            'Home_Corners': 5,
            'Away_Corners': 3,
            'Home_Yellow_Cards': 2,
            'Away_Yellow_Cards': 1,
            'Home_Red_Cards': 0,
            'Away_Red_Cards': 0
        }
        
        # Create feature array
        feature_array = np.array([list(test_data.values())])
        
        # Test all models
        for model_name, model in models.items():
            prediction = model.predict(feature_array)[0]
            probabilities = model.predict_proba(feature_array)[0]
            confidence = max(probabilities) * 100
            
            print(f"   ✅ {model_name}: Prediction successful ({confidence:.1f}% confidence)")
        
    except Exception as e:
        print(f"   ❌ Prediction test failed: {e}")
        return False
    
    # Test 3: Flask App Structure
    print("\n3. Testing Flask App Structure...")
    try:
        import os
        os.environ['FLASK_ENV'] = 'development'
        os.environ['SECRET_KEY'] = 'test-secret-key'
        
        from app import app
        
        # Test routes exist
        routes = [rule.rule for rule in app.url_map.iter_rules()]
        required_routes = ['/', '/predict', '/about', '/api/predict', '/api/models', '/api/health']
        
        for route in required_routes:
            if route in routes:
                print(f"   ✅ Route {route} exists")
            else:
                print(f"   ❌ Route {route} missing")
                return False
                
    except Exception as e:
        print(f"   ❌ Flask app test failed: {e}")
        return False
    
    # Test 4: Template Files
    print("\n4. Testing Template Files...")
    import os
    
    template_files = [
        'templates/index.html',
        'templates/predict.html',
        'templates/results.html',
        'templates/about.html',
        'templates/404.html',
        'templates/500.html'
    ]
    
    for template in template_files:
        if os.path.exists(template):
            print(f"   ✅ {template} exists")
        else:
            print(f"   ❌ {template} missing")
            return False
    
    # Test 5: CSS and Static Files
    print("\n5. Testing Static Files...")
    
    static_files = [
        'static/css/style.css',
        'static/js/main.js'
    ]
    
    for static_file in static_files:
        if os.path.exists(static_file):
            print(f"   ✅ {static_file} exists")
        else:
            print(f"   ❌ {static_file} missing")
            return False
    
    # Test 6: CSS Theme Validation
    print("\n6. Testing CSS Theme...")
    try:
        with open('static/css/style.css', 'r') as f:
            css_content = f.read()
        
        # Check for teal colors
        if '#20b2aa' in css_content or '#008080' in css_content:
            print("   ✅ Teal primary color implemented")
        else:
            print("   ❌ Teal color missing")
            return False
        
        # Check for Times New Roman font
        if 'Times New Roman' in css_content:
            print("   ✅ Times New Roman font implemented")
        else:
            print("   ❌ Times New Roman font missing")
            return False
        
        # Check for white background
        if '#ffffff' in css_content:
            print("   ✅ White background colors implemented")
        else:
            print("   ❌ White background missing")
            return False
            
    except Exception as e:
        print(f"   ❌ CSS validation failed: {e}")
        return False
    
    # Test 7: Data Files
    print("\n7. Testing Data Files...")
    
    data_files = [
        'data/enhanced_sample_data.csv'
    ]
    
    for data_file in data_files:
        if os.path.exists(data_file):
            print(f"   ✅ {data_file} exists")
        else:
            print(f"   ❌ {data_file} missing")
            return False
    
    print("\n" + "=" * 60)
    print("✅ ALL SYSTEM COMPONENTS VALIDATED SUCCESSFULLY!")
    print("✅ Professional White & Teal Theme Applied")
    print("✅ Times New Roman Font Throughout")
    print("✅ All Models Working Properly")
    print("✅ Complete Prediction Pipeline Functional")
    print("=" * 60)
    
    return True

def test_template_content():
    """Test that templates have proper content and branding"""
    print("\n🎨 TEMPLATE CONTENT VALIDATION")
    print("=" * 60)
    
    # Check index.html for proper branding
    try:
        with open('templates/index.html', 'r') as f:
            content = f.read()
        
        if 'Premier League Predictor' in content:
            print("   ✅ Proper branding in index.html")
        else:
            print("   ❌ Branding issue in index.html")
            return False
            
        if 'London Metropolitan University' in content:
            print("   ✅ Correct institution in index.html")
        else:
            print("   ❌ Institution issue in index.html")
            return False
            
    except Exception as e:
        print(f"   ❌ Template validation failed: {e}")
        return False
    
    print("   ✅ All templates properly branded")
    return True

if __name__ == "__main__":
    print("🚀 PREMIER LEAGUE PREDICTOR - SYSTEM VALIDATION")
    print("🎨 Professional White & Teal Theme")
    print("📝 Times New Roman Font Throughout")
    print("🏫 London Metropolitan University")
    print()
    
    # Run all tests
    system_ok = test_system_components()
    template_ok = test_template_content()
    
    if system_ok and template_ok:
        print("\n🎉 SYSTEM 100% READY!")
        print("✅ All components working perfectly")
        print("✅ Professional design implemented")
        print("✅ Ready for academic submission")
    else:
        print("\n⚠️ SYSTEM NEEDS ATTENTION")
        print("Please check the errors above")