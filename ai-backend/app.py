from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
from sklearn.ensemble import IsolationForest
from datetime import datetime
import json
import pandas as pd

app = Flask(__name__)
CORS(app)  # Enable CORS for all domains

class VotingAnomalyDetector:
    def __init__(self):
        self.isolation_forest = IsolationForest(contamination=0.1, random_state=42)
    
    def analyze_voting_patterns(self, votes_data):
        """
        Analyze voting data for anomalies using multiple detection methods
        """
        if not votes_data or len(votes_data) < 2:
            return {
                "status": "✅ Clean",
                "anomalies_detected": 0,
                "analysis": "Insufficient data for anomaly detection (need at least 2 votes)",
                "confidence": "N/A"
            }
        
        # Convert to DataFrame for easier analysis
        df = pd.DataFrame(votes_data)
        
        # Extract features for anomaly detection
        features = self._extract_features(df)
        
        # Run anomaly detection
        anomalies = self._detect_anomalies(features, df)
        
        # Generate report
        return self._generate_report(anomalies, df)
    
    def _extract_features(self, df):
        """Extract features for anomaly detection"""
        features = []
        
        # Convert timestamps to datetime
        df['datetime'] = pd.to_datetime(df['timestamp'], unit='ms')
        df = df.sort_values('datetime')
        
        # Feature 1: Time between votes (in seconds)
        time_diffs = df['datetime'].diff().dt.total_seconds().fillna(0)
        
        # Feature 2: Voting frequency per candidate
        candidate_counts = df['candidate'].value_counts()
        
        for i, row in df.iterrows():
            vote_features = []
            
            # Time-based features
            if i > 0:
                time_since_last = time_diffs.iloc[i]
                vote_features.append(time_since_last)
            else:
                vote_features.append(0)
            
            # Candidate popularity (normalized)
            candidate_popularity = candidate_counts[row['candidate']] / len(df)
            vote_features.append(candidate_popularity)
            
            # Hour of day (0-23)
            hour = row['datetime'].hour
            vote_features.append(hour)
            
            features.append(vote_features)
        
        return np.array(features)
    
    def _detect_anomalies(self, features, df):
        """Detect anomalies using Isolation Forest and rule-based detection"""
        anomalies = {
            'isolation_forest': [],
            'time_based': [],
            'pattern_based': []
        }
        
        # Isolation Forest detection
        if len(features) >= 3:  # Need minimum samples for Isolation Forest
            outliers = self.isolation_forest.fit_predict(features)
            anomaly_indices = np.where(outliers == -1)[0]
            anomalies['isolation_forest'] = anomaly_indices.tolist()
        
        # Rule-based time anomaly detection
        df['datetime'] = pd.to_datetime(df['timestamp'], unit='ms')
        df = df.sort_values('datetime')
        time_diffs = df['datetime'].diff().dt.total_seconds()
        
        # Flag votes that are suspiciously fast (< 10 seconds)
        fast_votes = time_diffs[time_diffs < 10].index.tolist()
        anomalies['time_based'] = [i-1 for i in fast_votes if i > 0]  # Adjust index
        
        # Pattern-based detection
        # Flag if same candidate gets >80% of votes (potential manipulation)
        candidate_counts = df['candidate'].value_counts()
        total_votes = len(df)
        dominant_threshold = 0.8
        
        for candidate, count in candidate_counts.items():
            if count / total_votes > dominant_threshold and total_votes > 3:
                candidate_votes = df[df['candidate'] == candidate].index.tolist()
                anomalies['pattern_based'].extend(candidate_votes)
        
        return anomalies
    
    def _generate_report(self, anomalies, df):
        """Generate human-readable anomaly report"""
        total_anomalies = len(set(
            anomalies['isolation_forest'] + 
            anomalies['time_based'] + 
            anomalies['pattern_based']
        ))
        
        total_votes = len(df)
        
        if total_anomalies == 0:
            return {
                "status": "✅ Clean",
                "anomalies_detected": 0,
                "analysis": f"Analyzed {total_votes} votes. No suspicious patterns detected. Voting appears legitimate.",
                "confidence": "High",
                "recommendations": None
            }
        
        # Categorize severity
        anomaly_rate = total_anomalies / total_votes
        
        if anomaly_rate < 0.1:
            severity = "Low"
            status = "⚠️ Minor Issues"
        elif anomaly_rate < 0.3:
            severity = "Medium"
            status = "🚨 Suspicious Activity"
        else:
            severity = "High"
            status = "🔴 Critical Issues"
        
        # Generate detailed analysis
        analysis_parts = []
        
        if anomalies['time_based']:
            analysis_parts.append(f"{len(anomalies['time_based'])} votes cast unusually quickly")
        
        if anomalies['pattern_based']:
            analysis_parts.append("Detected potential vote manipulation patterns")
        
        if anomalies['isolation_forest']:
            analysis_parts.append(f"{len(anomalies['isolation_forest'])} votes flagged by ML algorithm")
        
        analysis = f"Found {total_anomalies} anomalous votes out of {total_votes} total. " + "; ".join(analysis_parts) + "."
        
        recommendations = None
        if severity in ["Medium", "High"]:
            recommendations = "Manual review recommended. Consider investigating vote timing and patterns."
        
        return {
            "status": status,
            "anomalies_detected": total_anomalies,
            "analysis": analysis,
            "confidence": f"{severity} confidence",
            "recommendations": recommendations,
            "anomaly_rate": f"{anomaly_rate:.1%}"
        }

# Initialize the detector
detector = VotingAnomalyDetector()

@app.route('/')
def home():
    return {
        "message": "AI Voting Fraud Detection API",
        "status": "running",
        "endpoints": {
            "/analyze": "POST - Analyze voting data for anomalies"
        }
    }

@app.route('/analyze', methods=['POST'])
def analyze_votes():
    """
    Analyze voting data for fraud/anomalies
    Expected input: {"votes": [{"candidate": "Alice", "timestamp": 1234567890, "voter": "0x..."}]}
    """
    try:
        data = request.get_json()
        
        if not data or 'votes' not in data:
            return jsonify({
                "error": "Invalid input. Expected JSON with 'votes' array"
            }), 400
        
        votes = data['votes']
        
        if not isinstance(votes, list):
            return jsonify({
                "error": "Votes must be an array"
            }), 400
        
        # Analyze the voting data
        result = detector.analyze_voting_patterns(votes)
        
        # Add metadata
        result['total_votes_analyzed'] = len(votes)
        result['analysis_timestamp'] = datetime.now().isoformat()
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({
            "error": f"Analysis failed: {str(e)}",
            "status": "❌ Error"
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "AI Voting Fraud Detection",
        "timestamp": datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("🤖 Starting AI Voting Fraud Detection Backend...")
    print("📡 Server will run on http://localhost:5000")
    print("🔍 Endpoint: POST /analyze")
    print("💡 Use Ctrl+C to stop the server")
    
    app.run(debug=True, host='0.0.0.0', port=5000)