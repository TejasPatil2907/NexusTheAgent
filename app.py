import os
from dotenv import load_dotenv
import re
import requests
from flask import Flask, request, render_template_string
import google.generativeai as genai

# Load environment variables from .env file
load_dotenv()

# ---- API KEY SETUP ----
NEWSAPI_KEY = os.getenv("NEWSAPI_KEY")
GENAI_API_KEY = os.getenv("GENAI_API_KEY")

# Configure Google Generative AI
genai.configure(api_key=GENAI_API_KEY)
model = genai.GenerativeModel(model_name="models/gemini-2.0-flash")

# ---- HTML TEMPLATE ----
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>NEXUS THE AGENT</title>
    <link href="https://fonts.googleapis.com/css2?family=VT323&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-color: #0d0d0d;
            --main-color: #00ff00;
            --highlight-color: #ff00ff;
            --border-color: #008800;
        }

        body {
            font-family: 'VT323', monospace;
            background-color: var(--bg-color);
            color: var(--main-color);
            margin: 0;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            overflow: hidden;
            position: relative;
        }

        /* Static noise effect */
        body::before {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="4" height="4"><filter id="a"><feTurbulence baseFrequency="0.9" numOctaves="3" result="b"/><feColorMatrix in="b" type="saturate" values="0"/></filter><rect width="100%" height="100%" filter="url(%23a)"/></svg>');
            opacity: 0.1;
            z-index: -2;
            pointer-events: none;
        }

        /* Glitch effect on header */
        .glitch {
            position: relative;
        }
        .glitch:before,
        .glitch:after {
            content: attr(data-text);
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: var(--bg-color);
            overflow: hidden;
            clip: rect(0, 900px, 0, 0);
        }
        .glitch:before {
            left: -2px;
            text-shadow: 1px 0 var(--highlight-color);
            animation: glitch-anim 2s infinite linear alternate-reverse;
        }
        .glitch:after {
            left: 2px;
            text-shadow: -1px 0 var(--main-color);
            animation: glitch-anim2 2.5s infinite linear alternate-reverse;
        }

        @keyframes glitch-anim {
            0% { clip: rect(40px, 9999px, 80px, 0); }
            10% { clip: rect(100px, 9999px, 20px, 0); }
            20% { clip: rect(60px, 9999px, 120px, 0); }
            30% { clip: rect(10px, 9999px, 50px, 0); }
            40% { clip: rect(90px, 9999px, 10px, 0); }
            50% { clip: rect(50px, 9999px, 110px, 0); }
            60% { clip: rect(120px, 9999px, 70px, 0); }
            70% { clip: rect(30px, 9999px, 90px, 0); }
            80% { clip: rect(80px, 9999px, 40px, 0); }
            90% { clip: rect(110px, 9999px, 60px, 0); }
            100% { clip: rect(20px, 9999px, 100px, 0); }
        }

        @keyframes glitch-anim2 {
            0% { clip: rect(20px, 9999px, 100px, 0); }
            10% { clip: rect(10px, 9999px, 50px, 0); }
            20% { clip: rect(90px, 9999px, 10px, 0); }
            30% { clip: rect(50px, 9999px, 110px, 0); }
            40% { clip: rect(120px, 9999px, 70px, 0); }
            50% { clip: rect(30px, 9999px, 90px, 0); }
            60% { clip: rect(80px, 9999px, 40px, 0); }
            70% { clip: rect(110px, 9999px, 60px, 0); }
            80% { clip: rect(20px, 9999px, 100px, 0); }
            90% { clip: rect(40px, 9999px, 80px, 0); }
            100% { clip: rect(60px, 9999px, 120px, 0); }
        }

        .container {
            background: #1a1a1a;
            padding: 30px;
            border: 2px solid var(--main-color);
            box-shadow: 0 0 20px var(--main-color);
            max-width: 600px;
            width: 90%;
            text-align: center;
            z-index: 1;
        }

        h1 {
            font-size: 1.5rem;
            margin-bottom: 25px;
            text-transform: uppercase;
            letter-spacing: 5px;
            color: var(--main-color);
        }

        textarea {
            display: block;
            box-sizing: border-box;
            width: 100%;
            padding: 10px;
            font-size: 0.9rem;
            font-family: 'VT323', monospace;
            background: var(--bg-color);
            color: var(--main-color);
            border: 2px solid var(--border-color);
            margin-bottom: 20px;
            resize: vertical;
        }

        textarea:focus {
            outline: none;
            border-color: var(--main-color);
            box-shadow: 0 0 10px var(--main-color);
        }

        button {
            background-color: var(--main-color);
            color: var(--bg-color);
            border: none;
            padding: 10px 20px;
            font-size: 1rem;
            font-family: 'VT323', monospace;
            cursor: pointer;
            transition: all 0.2s;
            text-transform: uppercase;
        }

        button:hover {
            background-color: var(--highlight-color);
            color: var(--bg-color);
            box-shadow: 0 0 10px var(--highlight-color);
            transform: translateY(-2px);
        }

        .result-box {
            margin-top: 30px;
            padding: 15px;
            line-height: 1.4;
            background: #1a1a1a;
            border: 2px solid var(--border-color);
            text-align: left;
            white-space: pre-wrap;
            max-height: 300px;
            overflow-y: auto;
        }

        .result-box strong {
            color: var(--highlight-color);
        }

        .loading-overlay {
            display: none;
            position: absolute;
            top: 0; left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.95);
            z-index: 2;
            align-items: center;
            justify-content: center;
            flex-direction: column;
        }
        
        .loader {
            width: 50px;
            height: 50px;
            position: relative;
        }
        .loader:before, .loader:after {
            content: '';
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            border: 4px solid var(--main-color);
            border-radius: 50%;
            animation: pulse 1.5s ease-out infinite;
        }
        .loader:after {
            width: 60px;
            height: 60px;
            animation-delay: -0.5s;
        }

        @keyframes pulse {
            0% { transform: translate(-50%, -50%) scale(0.5); opacity: 1; }
            100% { transform: translate(-50%, -50%) scale(1.2); opacity: 0; }
        }

        .loader-text {
            margin-top: 15px;
            color: var(--main-color);
            text-shadow: 0 0 5px var(--main-color);
        }

        .verdict-CORRECT { color: #39ff14; }
        .verdict-WRONG { color: #ff073a; }
        .verdict-UNVERIFIABLE { color: #ffff00; }
        .verdict-ERROR { color: #ff073a; }
        .verdict-INVALID { color: #ffff00; }
        
        .accuracy-bar {
            height: 8px;
            background: var(--border-color);
            margin: 10px 0;
            border: 1px solid var(--main-color);
        }

        .accuracy-fill {
            height: 100%;
            background-color: var(--main-color);
            transition: width 0.5s ease-out;
            animation: scanline 0.5s infinite linear;
        }
        
        @keyframes scanline {
            from { background-position-y: 0; }
            to { background-position-y: 100%; }
        }
    </style>
</head>
<body>
    <div class="container" id="main-container">
        <h1 class="glitch" data-text="NEXUS THE AGENT">NEXUS THE AGENT</h1>
        <form id="factForm">
            <textarea name="claim" rows="5" placeholder="> NEXUS_THE_AGENT_PROMPT" required></textarea>
            <button type="submit">> ANALYZE_DATA</button>
        </form>
        {% if result %}
        <div class="result-box" id="result-box">
            <strong>> CLAIM:</strong> {{ claim }}
            <br><br>
            <strong>> STATUS:</strong> <span class="verdict-{{ verdict_class }}">{{ verdict_text }}</span>
            <div class="accuracy-bar"><div class="accuracy-fill" style="width:{{ accuracy }}%;"></div></div>
            <br>
            <strong>> EXPLANATION:</strong><br>
            {{ explanation }}
        </div>
        {% endif %}
    </div>

    <div class="loading-overlay" id="loading">
        <div class="loader"></div>
        <div class="loader-text">_NEXUS_ANALYZING_DATA...</div>
    </div>

    <script>
        document.getElementById('factForm').addEventListener('submit', function(event) {
            event.preventDefault();
            const claim = document.querySelector('textarea[name="claim"]').value;

            document.getElementById("main-container").style.display = "none";
            const loader = document.getElementById("loading");
            loader.style.display = "flex";

            fetch("/", {
                method: "POST",
                headers: { "Content-Type": "application/x-www-form-urlencoded" },
                body: "claim=" + encodeURIComponent(claim)
            })
            .then(response => response.text())
            .then(html => {
                document.open();
                document.write(html);
                document.close();
            });
        });

        document.querySelector('textarea[name="claim"]').addEventListener('keydown', function(event) {
            if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault();
                document.querySelector('button[type="submit"]').click();
            }
        });
    </script>
</body>
</html>
"""

# ---- Flask App ----
app = Flask(__name__)

def query_sources(claim):
    sources = {'news': []}
    if not NEWSAPI_KEY:
        return sources
    try:
        news_response = requests.get(
            "https://newsapi.org/v2/everything",
            params={"q": claim, "apiKey": NEWSAPI_KEY, "language": "en", "pageSize": 5},
            timeout=10
        ).json()
        if news_response.get("status") == "ok":
            sources['news'] = [f"{a['title']} ({a['source']['name']})" for a in news_response.get("articles", [])]
    except Exception:
        pass
    return sources

def fact_check(claim):
    if len(claim.strip()) < 5 or len(claim.split()) < 2:
        return {
            'accuracy': 0,
            'verdict': 'INVALID',
            'explanation': 'Please provide a complete factual statement.'
        }

    sources = query_sources(claim)
    prompt = f"""You are a senior fact-checker. Analyze the following claim:

    "{claim}"

    Sources:
    - News: {sources['news'] or 'None'}

    Respond in this format:
    Accuracy: [0-100]%
    Verdict: [CORRECT, WRONG, UNVERIFIABLE]
    Explanation: Detailed reasoning with evidence from the sources if any. If no evidence is found, state that clearly."""

    try:
        response = model.generate_content(prompt)
        raw_text = response.text.strip()
        
        # Regex to parse the output
        accuracy_match = re.search(r'Accuracy:\s*(\d+)%', raw_text)
        verdict_match = re.search(r'Verdict:\s*(CORRECT|WRONG|UNVERIFIABLE)', raw_text)
        explanation_match = re.search(r'Explanation:\s*(.+)', raw_text, re.DOTALL)

        accuracy = int(accuracy_match.group(1)) if accuracy_match else 50
        verdict_text = verdict_match.group(1) if verdict_match else "UNVERIFIABLE"
        explanation = explanation_match.group(1).strip() if explanation_match else "No explanation provided."

        return {
            'accuracy': accuracy,
            'verdict': verdict_text,
            'explanation': explanation
        }

    except Exception as e:
        return {
            'accuracy': 0,
            'verdict': 'ERROR',
            'explanation': f'Failed to process the request: {str(e)}'
        }

@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    claim = ""
    verdict_text = ""
    verdict_class = ""
    accuracy = 0
    explanation = ""

    if request.method == "POST":
        claim = request.form.get("claim", "").strip()
        if claim:
            check = fact_check(claim)
            result = True
            accuracy = check['accuracy']
            explanation = check['explanation']
            verdict_text = check['verdict']
            verdict_class = check['verdict'] # Used for CSS styling

            # Mapping for display text
            verdict_map = {
                "CORRECT": "CORRECT",
                "WRONG": "WRONG",
                "UNVERIFIABLE": "UNVERIFIABLE",
                "INVALID": "INVALID",
                "ERROR": "ERROR"
            }
            verdict_text = verdict_map.get(verdict_text, verdict_text)

    return render_template_string(HTML, result=result, claim=claim, verdict_text=verdict_text, verdict_class=verdict_class, accuracy=accuracy, explanation=explanation)

if __name__ == "__main__":
    app.run(debug=True)