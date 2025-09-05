import os
import json
import subprocess
import sys
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DATA_FILE = 'data.json'
LOCK_FILE = 'worker.lock' # Define the lock file name

@app.route('/api/sentiment', methods=['GET'])
def get_sentiment_data():
    """
    Reads and returns the data from the last completed worker run.
    """
    try:
        with open(DATA_FILE, 'r') as f:
            data = json.load(f)
        return jsonify(data)
    except FileNotFoundError:
        return jsonify({"error": "Data file not found. Please trigger a fetch first."}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/fetch-data', methods=['POST'])
def fetch_data():
    """
    Triggers the worker.py script, but only if the lock file doesn't exist.
    """
    # Check for the existence of the lock file
    if os.path.exists(LOCK_FILE):
        return jsonify({"message": "A worker process is already running. Please wait for it to complete."}), 429

    data = request.get_json()
    if not data or 'timespan' not in data:
        return jsonify({"error": "Missing 'timespan' in request body"}), 400
    
    timespan = data.get('timespan')
    print(f"API: Received request to fetch data for timespan: {timespan}")
    
    try:
        # Create the lock file before starting the process
        with open(LOCK_FILE, 'w') as f:
            pass # Create an empty file
            
        command = [sys.executable, 'worker.py', timespan]
        subprocess.Popen(command)
        return jsonify({"message": f"Worker process started for timespan '{timespan}'."})
    except Exception as e:
        # Clean up lock file on error
        if os.path.exists(LOCK_FILE):
            os.remove(LOCK_FILE)
        return jsonify({"error": f"Failed to start worker process: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)