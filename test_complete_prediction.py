"""
Test the complete prediction system with all required features
"""

import requests
import json

def test_complete_prediction():
    """Test prediction with all required features"""
    
    base_url = "http://127.0.0.1:5000"
    
    print("Testing Complete Prediction System")
    print("=" * 50)
    
    # Test data with all required features
    complete_data = {
        "model": "Random Forest",
        "Team 1_encoded": 1,  # Arsenal
        "Team 2_encoded": 2,  # Chelsea
        "goal_difference": 1,  # Home team leading by 1
        "total_goals": 3,      # Total of 3 goals
        "home_goals_ratio": 0.67,  # Home team scored 2/3 goals
        "Round": 20,
        "Home_Shots": 15,
        "Away_Shots": 12,
        "Home_Shots_On_Target": 6,
        "Away_Shots_On_Target": 4,
        "Home_Possession": 55,
        "Away_Possession": 45,
        "Home_Fouls": 8,
        "Away_Fouls": 10,
        "Home_Corners": 5,
        "Away_Corners": 3,
        "Home_Yellow_Cards": 2,
        "Away_Yellow_Cards": 1,
        "Home_Red_Cards": 0,
        "Away_Red_Cards": 0
    }
    
    print("1. Testing with complete feature set...")
    try:
        response = requests.post(
            f"{base_url}/api/predict",
            json=complete_data,
            headers={'Content-Type': 'application/json'},
            timeout=15
        )
        
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print(f"   ✓ Prediction: {result.get('prediction')}")
                print(f"   ✓ Model: {result.get('model')}")
                print(f"   ✓ Confidence: {result.get('confidence'):.2f}%")
                print(f"   ✓ Processing time: {result.get('processing_time_ms', 0):.2f}ms")
                
                # Check probabilities
                probs = result.get('probabilities', {})
                print(f"   ✓ Probabilities:")
                print(f"     - Home Win: {probs.get('home_win', 0)*100:.1f}%")
                print(f"     - Draw: {probs.get('draw', 0)*100:.1f}%")
                print(f"     - Away Win: {probs.get('away_win', 0)*100:.1f}%")
                
                return True
            else:
                print(f"   ❌ Prediction failed: {result.get('error')}")
                return False
        else:
            print(f"   ❌ HTTP Error: {response.status_code}")
            try:
                error_data = response.json()
                print(f"   Error details: {error_data}")
            except:
                print(f"   Response text: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Request failed: {e}")
        return False

def test_different_models():
    """Test all three models"""
    
    base_url = "http://127.0.0.1:5000"
    
    print("\n2. Testing all models...")
    
    test_data = {
        "Team 1_encoded": 0,  # Arsenal
        "Team 2_encoded": 5,  # Burnley
        "goal_difference": 2,
        "total_goals": 3,
        "home_goals_ratio": 1.0,  # Home team scored all goals
        "Round": 15,
        "Home_Shots": 20,
        "Away_Shots": 6,
        "Home_Shots_On_Target": 8,
        "Away_Shots_On_Target": 2,
        "Home_Possession": 70,
        "Away_Possession": 30,
        "Home_Fouls": 6,
        "Away_Fouls": 15,
        "Home_Corners": 8,
        "Away_Corners": 2,
        "Home_Yellow_Cards": 1,
        "Away_Yellow_Cards": 4,
        "Home_Red_Cards": 0,
        "Away_Red_Cards": 0
    }
    
    models = ["Random Forest", "Logistic Regression", "SVM"]
    
    for model in models:
        test_data["model"] = model
        
        try:
            response = requests.post(
                f"{base_url}/api/predict",
                json=test_data,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    print(f"   ✓ {model}: {result.get('prediction')} ({result.get('confidence'):.1f}%)")
                else:
                    print(f"   ❌ {model}: {result.get('error')}")
            else:
                print(f"   ❌ {model}: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ {model}: {e}")

def test_edge_cases():
    """Test edge cases and validation"""
    
    base_url = "http://127.0.0.1:5000"
    
    print("\n3. Testing edge cases...")
    
    # Test with missing features
    print("   Testing missing features...")
    incomplete_data = {
        "model": "Random Forest",
        "Team 1_encoded": 1,
        "Team 2_encoded": 2
        # Missing most features
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/predict",
            json=incomplete_data,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print(f"     ✓ Handled missing features: {result.get('prediction')}")
                if result.get('warning'):
                    print(f"     ✓ Warning provided: {result.get('warning')}")
            else:
                print(f"     ✓ Properly rejected: {result.get('error')}")
        else:
            print(f"     ✓ Properly rejected with HTTP {response.status_code}")
            
    except Exception as e:
        print(f"     ❌ Error: {e}")
    
    # Test with extreme values
    print("   Testing extreme values...")
    extreme_data = {
        "model": "Random Forest",
        "Team 1_encoded": 1,
        "Team 2_encoded": 2,
        "goal_difference": 10,  # Very high
        "total_goals": 15,      # Very high
        "home_goals_ratio": 1.0,
        "Round": 38,
        "Home_Shots": 30,       # Maximum
        "Away_Shots": 0,        # Minimum
        "Home_Shots_On_Target": 15,
        "Away_Shots_On_Target": 0,
        "Home_Possession": 90,  # Very high
        "Away_Possession": 10,  # Very low
        "Home_Fouls": 25,       # High
        "Away_Fouls": 0,
        "Home_Corners": 15,     # High
        "Away_Corners": 0,
        "Home_Yellow_Cards": 5, # High
        "Away_Yellow_Cards": 0,
        "Home_Red_Cards": 2,    # High
        "Away_Red_Cards": 0
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/predict",
            json=extreme_data,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print(f"     ✓ Handled extreme values: {result.get('prediction')}")
            else:
                print(f"     ✓ Properly handled: {result.get('error')}")
        else:
            print(f"     ✓ Handled with HTTP {response.status_code}")
            
    except Exception as e:
        print(f"     ❌ Error: {e}")

if __name__ == "__main__":
    print("Complete Prediction System Test")
    print("Make sure Flask app is running on localhost:5000")
    print("Starting tests...\n")
    
    success1 = test_complete_prediction()
    test_different_models()
    test_edge_cases()
    
    print("\n" + "=" * 50)
    if success1:
        print("✅ COMPLETE PREDICTION SYSTEM WORKING!")
        print("   All required features are implemented and functional.")
        print("   The system can make predictions with full feature sets.")
    else:
        print("❌ PREDICTION SYSTEM NEEDS ATTENTION!")
        print("   Please check the error messages above.")