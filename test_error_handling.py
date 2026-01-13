"""
Test script for error handling functionality
"""

import requests
import json
import time

def test_api_endpoints():
    """Test various API endpoints and error conditions"""
    
    base_url = "http://localhost:5000"
    
    print("Testing API Error Handling")
    print("=" * 50)
    
    # Test 1: Health check
    print("\n1. Testing health check endpoint...")
    try:
        response = requests.get(f"{base_url}/api/health", timeout=5)
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
    except requests.exceptions.RequestException as e:
        print(f"   Error: {e}")
    
    # Test 2: Models info
    print("\n2. Testing models info endpoint...")
    try:
        response = requests.get(f"{base_url}/api/models", timeout=5)
        print(f"   Status: {response.status_code}")
        data = response.json()
        print(f"   Available models: {data.get('available_models', [])}")
        print(f"   Feature count: {data.get('feature_count', 0)}")
    except requests.exceptions.RequestException as e:
        print(f"   Error: {e}")
    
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
            timeout=10
        )
        print(f"   Status: {response.status_code}")
        data = response.json()
        if data.get('success'):
            print(f"   Prediction: {data.get('prediction')}")
            print(f"   Confidence: {data.get('confidence'):.2f}%")
            print(f"   Processing time: {data.get('processing_time_ms', 0):.2f}ms")
        else:
            print(f"   Error: {data.get('error')}")
    except requests.exceptions.RequestException as e:
        print(f"   Error: {e}")
    
    # Test 4: Invalid JSON
    print("\n4. Testing invalid JSON...")
    try:
        response = requests.post(
            f"{base_url}/api/predict",
            data="invalid json",
            headers={'Content-Type': 'application/json'},
            timeout=5
        )
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
    except requests.exceptions.RequestException as e:
        print(f"   Error: {e}")
    
    # Test 5: Missing features
    print("\n5. Testing missing features...")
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
            timeout=5
        )
        print(f"   Status: {response.status_code}")
        data = response.json()
        if data.get('success'):
            print(f"   Prediction: {data.get('prediction')}")
            print(f"   Warning: {data.get('warning', 'None')}")
        else:
            print(f"   Error: {data.get('error')}")
    except requests.exceptions.RequestException as e:
        print(f"   Error: {e}")
    
    # Test 6: Invalid model
    print("\n6. Testing invalid model...")
    invalid_model_data = {
        "model": "NonExistentModel",
        "Team 1_encoded": 1,
        "Team 2_encoded": 2
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/predict",
            json=invalid_model_data,
            headers={'Content-Type': 'application/json'},
            timeout=5
        )
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
    except requests.exceptions.RequestException as e:
        print(f"   Error: {e}")
    
    # Test 7: Invalid feature values
    print("\n7. Testing invalid feature values...")
    invalid_values_data = {
        "model": "Random Forest",
        "Team 1_encoded": "not_a_number",
        "Team 2_encoded": 2
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/predict",
            json=invalid_values_data,
            headers={'Content-Type': 'application/json'},
            timeout=5
        )
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
    except requests.exceptions.RequestException as e:
        print(f"   Error: {e}")
    
    # Test 8: Batch prediction
    print("\n8. Testing batch prediction...")
    batch_data = {
        "model": "Random Forest",
        "matches": [
            {
                "id": "match1",
                "Team 1_encoded": 1,
                "Team 2_encoded": 2,
                "goal_difference": 1,
                "total_goals": 2,
                "home_goals_ratio": 1.0,
                "Round": 5
            },
            {
                "id": "match2",
                "Team 1_encoded": 3,
                "Team 2_encoded": 4,
                "goal_difference": -1,
                "total_goals": 1,
                "home_goals_ratio": 0.0,
                "Round": 6
            }
        ]
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/batch-predict",
            json=batch_data,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        print(f"   Status: {response.status_code}")
        data = response.json()
        if data.get('success'):
            print(f"   Processed: {data.get('processed_count')}/{data.get('total_count')}")
            print(f"   Success rate: {data.get('success_rate', 0):.1f}%")
            print(f"   Total processing time: {data.get('total_processing_time_ms', 0):.2f}ms")
        else:
            print(f"   Error: {data.get('error')}")
    except requests.exceptions.RequestException as e:
        print(f"   Error: {e}")
    
    # Test 9: 404 endpoint
    print("\n9. Testing 404 endpoint...")
    try:
        response = requests.get(f"{base_url}/api/nonexistent", timeout=5)
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
    except requests.exceptions.RequestException as e:
        print(f"   Error: {e}")
    
    print("\n" + "=" * 50)
    print("Error handling tests completed!")

if __name__ == "__main__":
    print("Make sure the Flask app is running on localhost:5000")
    print("Starting tests in 3 seconds...")
    time.sleep(3)
    test_api_endpoints()