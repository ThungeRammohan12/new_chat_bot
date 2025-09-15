import requests
import json
import os

def ask_llm(prompt, model="deepseek/deepseek-chat-v3-0324:free"):
    api_key = os.getenv("OPENROUTER_API_KEY")   # ✅ fixed
    if not api_key:
        return "⚠️ Missing API key. Please set OPENROUTER_API_KEY."

    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    print(prompt,"sanjev")
    data = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
    }

    try:
        response = requests.post(url, headers=headers, data=json.dumps(data))
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"].strip()
    except Exception as e:
        return f"⚠️ API Error: {str(e)} | Response: {getattr(response, 'text', '')}"

# ---------------------------
# Helper functions for app.py
# ---------------------------

def generate_greeting(name: str) -> str:
    return f"Hello {name}, welcome to your interview session! Let's get started."

def get_candidate_questions(tech_stack: str):
    """Generate ONLY interview questions, no extra text."""
    prompt = f"""
    You are an interviewer bot. 
    Generate exactly 5 concise technical interview questions 
    based ONLY on this tech stack: {tech_stack}.
    
    Rules:
    - Do not add greetings, explanations, or numbering styles like '1.', 'Q:'.
    - Each line must contain only one clear question.
    - Output must be plain text, one question per line.
    """

    response = ask_llm(prompt)

    if response.startswith("⚠️"):   # API failure
        return response
    else:
        # Clean & filter to ensure only questions are returned
        questions = []
        for line in response.split("\n"):
            line = line.strip()
            if line and ("?" in line):   # keep only question-like lines
                questions.append(line)

        # fallback: if nothing valid came, provide default questions
        if not questions:
            questions = [
                "Can you explain a recent project where you applied your skills?",
                "How do you optimize code performance in your stack?",
                "What debugging methods do you use?",
                "How do you handle scalability in applications?",
                "Can you explain a challenge you solved using this tech stack?"
            ]
        return questions

