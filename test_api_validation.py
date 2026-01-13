"""
API Validation Test Script
Tests all API endpoints to ensure they work correctly
"""

import requests
import json
import time

def test_api_endpoints():
    """Test all API endpoints for final validation"""
    
    base_url = "http://127.0.0.1:5000"
    
    print("API Endpoint Validation Test")
    print("=" * 50)
    
    # Test 1: Health check
    print("\n1. Testing health check endpoint...")
    try:
        response = requests.get(f"{base_url}/api/health", timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Response: {data}")
            print("   ✓ Health check passed")
        else:
            print("   ❌ Health check failed")
            return False
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Error: {e}")
        return False
    
    # Test 2: Models info
    print("\n2. Testing models info endpoint...")
    try:
        response = requests.get(f"{base_url}/api/models", timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Available models: {data.get('available_models', [])}")
            print(f"   Feature count: {data.get('feature_count', 0)}")
            print("   ✓ Models info endpoint passed")
        else:
            print("   ❌ Models info endpoint failed")
            return False
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Error: {e}")
        return False
    
    # Test 3: Valid prediction
    print("\n3. Testing valid prediction...")
    valid_data = {
        "model": "Random Forest",
        "Team 1_encoded": 1,
        "Team 2_encoded": 2,
        "goal_difference": 0,
        "total_goals": 3,
        "home_goals_ratio": 0.6,
        "Round": 10,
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
    
    try:
        response = requests.post(
            f"{base_url}/api/predict",
            json=valid_data,
            headers={'Content-Type': 'application/json'},
            timeout=15
        )
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print(f"   Prediction: {data.get('prediction')}")
                print(f"   Confidence: {data.get('confidence'):.2f}%")
                print(f"   Processing time: {data.get('processing_time_ms', 0):.2f}ms")
                print("   ✓ Valid prediction passed")
            else:
                print(f"   ❌ Prediction failed: {data.get('error')}")
                return False
        else:
            print("   ❌ Prediction endpoint failed")
            return False
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Error: {e}")
        return False
    
    # Test 4: Batch prediction
    print("\n4. Testing batch prediction...")
    batch_data = {
        "model": "Logistic Regression",
        "matches": [
            {
                "id": "match1",
                "Team 1_encoded": 1,
                "Team 2_encoded": 2,
                "goal_difference": 1,
                "total_goals": 2,
                "home_goals_ratio": 1.0,
                "Round": 5,
                "Home_Shots": 10,
                "Away_Shots": 8,
                "Home_Shots_On_Target": 4,
                "Away_Shots_On_Target": 3,
                "Home_Possession": 60,
                "Away_Possession": 40,
                "Home_Fouls": 5,
                "Away_Fouls": 7,
                "Home_Corners": 4,
                "Away_Corners": 2,
                "Home_Yellow_Cards": 1,
                "Away_Yellow_Cards": 2,
                "Home_Red_Cards": 0,
                "Away_Red_Cards": 0
            },
            {
                "id": "match2",
                "Team 1_encoded": 3,
                "Team 2_encoded": 4,
                "goal_difference": -1,
                "total_goals": 1,
                "home_goals_ratio": 0.0,
                "Round": 6,
                "Home_Shots": 8,
                "Away_Shots": 12,
                "Home_Shots_On_Target": 2,
                "Away_Shots_On_Target": 5,
                "Home_Possession": 45,
                "Away_Possession": 55,
                "Home_Fouls": 8,
                "Away_Fouls": 6,
                "Home_Corners": 3,
                "Away_Corners": 6,
                "Home_Yellow_Cards": 2,
                "Away_Yellow_Cards": 1,
                "Home_Red_Cards": 0,
                "Away_Red_Cards": 0
            }
        ]
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/batch-predict",
            json=batch_data,
            headers={'Content-Type': 'application/json'},
            timeout=15
        )
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print(f"   Processed: {data.get('processed_count')}/{data.get('total_count')}")
                print(f"   Success rate: {data.get('success_rate', 0):.1f}%")
                print(f"   Total processing time: {data.get('total_processing_time_ms', 0):.2f}ms")
                print("   ✓ Batch prediction passed")
            else:
                print(f"   ❌ Batch prediction failed: {data.get('error')}")
                return False
        else:
            print("   ❌ Batch prediction endpoint failed")
            return False
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Error: {e}")
        return False
    
    # Test 5: Error handling - invalid model
    print("\n5. Testing error handling (invalid model)...")
    invalid_data = {
        "model": "NonExistentModel",
        "Team 1_encoded": 1,
        "Team 2_encoded": 2
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/predict",
            json=invalid_data,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        print(f"   Status: {response.status_code}")
        if response.status_code == 400:
            data = response.json()
            print(f"   Error message: {data.get('error')}")
            print("   ✓ Error handling passed")
        else:
            print("   ❌ Error handling failed - should return 400")
            return False
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Error: {e}")
        return False
    
    print("\n" + "=" * 50)
    print("✅ ALL API TESTS PASSED!")
    print("=" * 50)
    return True

def test_web_interface():
    """Test web interface endpoints"""
    
    base_url = "http://127.0.0.1:5000"
    
    print("\nWeb Interface Validation Test")
    print("=" * 50)
    
    # Test home page
    print("\n1. Testing home page...")
    try:
        response = requests.get(f"{base_url}/", timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✓ Home page accessible")
        else:
            print("   ❌ Home page failed")
            return False
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Error: {e}")
        return False
    
    # Test prediction page
    print("\n2. Testing prediction page...")
    try:
        response = requests.get(f"{base_url}/predict", timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✓ Prediction page accessible")
        else:
            print("   ❌ Prediction page failed")
            return False
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Error: {e}")
        return False
    
    # Test about page
    print("\n3. Testing about page...")
    try:
        response = requests.get(f"{base_url}/about", timeout=10)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✓ About page accessible")
        else:
            print("   ❌ About page failed")
            return False
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Error: {e}")
        return False
    
    print("\n" + "=" * 50)
    print("✅ ALL WEB INTERFACE TESTS PASSED!")
    print("=" * 50)
    return True

if __name__ == "__main__":
    print("Starting comprehensive API and Web Interface validation...")
    print("Waiting for Flask app to be ready...")
    time.sleep(3)
    
    api_success = test_api_endpoints()
    web_success = test_web_interface()
    
    if api_success and web_success:
        print("\n🎉 ALL VALIDATION TESTS PASSED!")
        print("   The Premier League Prediction system is fully functional.")
        print("   All API endpoints and web interface are working correctly.")
    else:
        print("\n⚠ SOME VALIDATION TESTS FAILED!")
        print("   Please check the error messages above.")