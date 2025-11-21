# app.py - OYELEYE | 23CG034147 - FIXED NOV 2025 VERSION
from flask import Flask, render_template, request, jsonify
import cohere
import sqlite3
from datetime import datetime
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)

# === GET YOUR COHERE API KEY FROM: https://dashboard.cohere.com/api-keys ===
COHERE_API_KEY = os.getenv('COHERE_API_KEY')

if not COHERE_API_KEY:
    print("ERROR: COHERE_API_KEY not found in .env file!")
    exit(1)
else:
    print("Cohere API Key loaded successfully!")

# Initialize Cohere client
co = cohere.Client(COHERE_API_KEY)

# Initialize database
def init_db():
    conn = sqlite3.connect('queries.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS user_query_log
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  timestamp TEXT, 
                  user_question TEXT, 
                  ai_response TEXT)''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/ask_ai', methods=['POST'])
def ask_ai():
    question = request.json.get('question', '').strip()
    
    if not question:
        return jsonify({"error": "Please enter a question!"}), 400

    try:
        # Use a LIVE model (updated for Nov 2025 - 'command' was removed Sept 2025)
        response = co.chat(
            model='command-r-08-2024',  # ← FIXED: Working model (fast & reliable)
            message=question,
            temperature=0.7,
            max_tokens=2048
        )
        
        answer = response.text.strip()

        # Save to database
        conn = sqlite3.connect('queries.db')
        c = conn.cursor()
        c.execute("INSERT INTO user_query_log (timestamp, user_question, ai_response) VALUES (?, ?, ?)",
                  (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), question, answer))
        conn.commit()
        conn.close()

        return jsonify({"answer": answer})

    except Exception as e:  # ← FIXED: Catch ALL errors (no more CohereError issue)
        error_msg = str(e)
        if "invalid api key" in error_msg.lower() or "401" in error_msg:
            error_msg = "Invalid Cohere API key. Check your .env file and regenerate the key."
        elif "model" in error_msg.lower() and "not found" in error_msg.lower():
            error_msg = "Model not available. Try updating your Cohere library."
        return jsonify({"error": f"AI Error: {error_msg}"}), 500

if __name__ == '__main__':
    print("Starting Flask app... Visit http://127.0.0.1:5000")
    app.run(debug=False, port=5000)