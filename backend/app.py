from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import json
import random

app = Flask(__name__)
CORS(app) # Allow requests from Android emulator / other origins

# If you want to use the real Gemini API, you would uncomment this and set your API key
# import google.generativeai as genai
# genai.configure(api_key=os.environ.get("GEMINI_API_KEY", "YOUR_API_KEY_HERE"))
# model = genai.GenerativeModel('gemini-pro')

@app.route('/api/overthink', methods=['POST'])
#we are doing some shitty work
def generate_overthinking():
    data = request.json
    if not data or 'input_text' not in data or 'mode' not in data:
        return jsonify({"error": "Missing input_text or mode"}), 400

    input_text = data['input_text']
    mode = data['mode']

    # --- REAL AI IMPLEMENTATION (Commented out until you add an API key) ---
    """
    prompt = f'''
    You are an overthinking human brain simulator. The user will provide a 'situation'.
    You must generate exactly 5 or 6 short lines of internal dialogue. 
    Each line must progressively escalate the level of overthinking.
    Make it relatable, slightly dramatic, and funny.

    Mode: {mode}
    Tone constraints:
    - Anxiety Mode: Worried, catastrophic escalation.
    - Comedy Mode: Exaggerated, absurdly funny leaps of logic.
    - Dark Mode: Savage, cynical, playfully pessimistic.
    - Philosophy Mode: Deep, existential, but humorously over-analytical.

    Situation: "{input_text}"

    Return ONLY a valid JSON array of strings, where each string is one line. No other markdown or text.
    '''
    try:
        response = model.generate_content(prompt)
        # Clean the response text to ensure it's valid JSON
        result_text = response.text.strip()
        if result_text.startswith("```json"):
            result_text = result_text.replace("```json", "").replace("```", "")
        
        lines = json.loads(result_text)
        return jsonify({"lines": lines})
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    """
    
    # --- MOCKED AI IMPLEMENTATION (For immediate testing) ---
    # We will simulate the AI generating a response so you can build the UI immediately!
    mock_responses = {
        "Anxiety": [
            f"I just thought about: {input_text}.",
            "Wait, did I handle that correctly?",
            "They are definitely judging me for it right now.",
            "What if everyone in the world finds out and laughs?",
            "I will never be able to show my face in public again.",
            "I guess I live in the woods now. Goodbye society."
        ],
        "Comedy": [
            f"So, {input_text} happened.",
            "Which means I'm basically a genius.",
            "Wait, if I'm a genius, why am I not a billionaire?",
            "Clearly, the universe is conspiring against my success.",
            "I should sue the universe. Yes, that's the only logical step.",
            "My lawyer is going to be so confused."
        ],
        "Dark": [
            f"Ah yes, {input_text}.",
            "Does it even matter in the grand scheme of the cosmos?",
            "The sun will explode in 5 billion years anyway.",
            "Everything we do is just a temporary distraction.",
            "Might as well just take a nap.",
            "A very long, unbothered nap."
        ],
        "Philosophy": [
            f"Contemplating: {input_text}.",
            "What is the true nature of this event?",
            "Are we defined by our actions, or by how we perceive them?",
            "If a tree falls in a forest and I overthink it, does it make a sound?",
            "I am therefore I stress.",
            "This requires at least 3 cups of coffee to decode."
        ]
    }

    # Select the mode, default to Anxiety if not found
    selected_response = mock_responses.get(mode, mock_responses["Anxiety"])
    
    # Return the mocked response
    return jsonify({"lines": selected_response})

if __name__ == '__main__':
    # Run on all interfaces so your Android emulator (10.0.2.2) or phone can reach it
    app.run(host='0.0.0.0', port=5000, debug=True)
