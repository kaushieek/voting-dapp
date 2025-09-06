#!/usr/bin/env python3
"""
Test script for the AI fraud detection backend
"""

import requests
import json
import time
from datetime import datetime

# Test data - simulating different voting scenarios
def generate_test_data():
    """Generate different types of voting data for testing"""
    
    # Normal voting pattern
    normal_votes = []
    base_time = int(time.time() * 1000) - 3600000  # 1 hour ago
    
    for i in range(10):
        normal_votes.append({
            "candidate": ["Alice", "Bob", "Charlie"][i % 3],
            "timestamp": base_time + (i * 120000) + (i * 30000),  # 2-5 minutes apart
            "voter": f"0x{''.join([f'{j:02x}' for j in range(20)])}{i:02d}"
        })
    
    # Suspicious fast voting pattern
    suspicious_votes = []
    fast_time = int(time.time() * 1000) - 1800000  # 30 minutes ago
    
    for i in range(8):
        suspicious_votes.append({
            "candidate": "Alice",  # All for same candidate
            "timestamp": fast_time + (i * 5000),  # 5 seconds apart - very fast!
            "voter": f"0xfast{''.join([f'{j:02x}' for j in range(18)])}{i:02d}"
        })
    
    # Mixed pattern with some normal and some suspicious
    mixed_votes = normal_votes + suspicious_votes
    
    return {
        "normal": normal_votes,
        "suspicious": suspicious_votes,
        "mixed": mixed_votes
    }

def test_ai_backend(votes_data, test_name):
    """Test the AI backend with voting data"""
    print(f"\n🧪 Testing: {test_name}")
    print(f"📊 Votes to analyze: {len(votes_data)}")
    
    try:
        # Send request to AI backend
        response = requests.post(
            'http://localhost:5000/analyze',
            json={'votes': votes_data},
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Status: {result['status']}")
            print(f"🔍 Anomalies Detected: {result['anomalies_detected']}")
            print(f"📝 Analysis: {result['analysis']}")
            print(f"🎯 Confidence: {result['confidence']}")
            
            if result.get('recommendations'):
                print(f"💡 Recommendations: {result['recommendations']}")
            
            if result.get('anomaly_rate'):
                print(f"📈 Anomaly Rate: {result['anomaly_rate']}")
                
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to AI backend. Make sure Flask server is running on localhost:5000")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def test_health_check():
    """Test if the AI backend is running"""
    print("🏥 Testing AI Backend Health...")
    
    try:
        response = requests.get('http://localhost:5000/health', timeout=5)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Backend is healthy!")
            print(f"📅 Timestamp: {result['timestamp']}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to AI backend on localhost:5000")
        print("💡 Make sure to run: python ai-backend/app.py")
        return False
    except Exception as e:
        print(f"❌ Health check error: {str(e)}")
        return False

if __name__ == "__main__":
    print("🤖 AI Voting Fraud Detection - Test Suite")
    print("=" * 50)
    
    # Test backend health first
    if not test_health_check():
        print("\n❌ Backend not running. Please start the Flask server first:")
        print("   cd ai-backend")
        print("   python app.py")
        exit(1)
    
    # Generate test data
    test_data = generate_test_data()
    
    # Run tests
    test_ai_backend(test_data["normal"], "Normal Voting Pattern")
    test_ai_backend(test_data["suspicious"], "Suspicious Fast Voting")
    test_ai_backend(test_data["mixed"], "Mixed Normal + Suspicious")
    
    # Test edge cases
    test_ai_backend([], "Empty Votes Array")
    test_ai_backend([{
        "candidate": "Alice",
        "timestamp": int(time.time() * 1000),
        "voter": "0x1234567890123456789012345678901234567890"
    }], "Single Vote")
    
    print("\n🎉 Testing completed!")
    print("\n💡 Next steps:")
    print("   1. Open frontend/index.html in your browser")
    print("   2. Connect MetaMask to Hardhat Local network")
    print("   3. Try voting and running AI audits!")
