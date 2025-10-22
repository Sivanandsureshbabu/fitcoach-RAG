import os
from datetime import datetime
from dotenv import load_dotenv
from tinydb import TinyDB, Query
from openai import OpenAI

# -----------------------
# Setup
# -----------------------
load_dotenv()
db = TinyDB("db.json")
User = Query()

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# -----------------------
# Helper: Get or create user
# -----------------------
def get_user(user_id):
    user = db.get(User.user_id == user_id)
    if not user:
        user = {
            "user_id": user_id,
            "requested_services": [],
            "weight": None,
            "height": None,
            "age": None,
            "gender": None,
            "last_chat": []
        }
        db.insert(user)
    return user

# -----------------------
# Helper: Save chat history
# -----------------------
def save_chat(user_id, query, response):
    user = db.get(User.user_id == user_id)
    if not user:
        return
    user["last_chat"].append({
        "date": str(datetime.now()),
        "query": query,
        "response": response
    })
    db.update(user, User.user_id == user_id)

# -----------------------
# Core: Generate AI response (GPT-3.5-Turbo)
# -----------------------
def generate_response(user_input, context, previous_chat):
    prompt = f"""
You are Fitness assistant, a friendly and professional AI fitness coach.
Use the given context and chat history to answer the user's question accurately.

Context:
{context}

Previous chat:
{previous_chat}

User asked:
{user_input}

Provide a helpful, step-by-step response in a motivational tone.
"""

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are FitGenie, a knowledgeable and motivational fitness assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        return response.choices[0].message.content.strip()

    except Exception as e:
        import traceback
        print("=== OpenAI API Error ===")
        traceback.print_exc()
        return f"⚠️ I ran into an error while processing your request: {e}"

# -----------------------
# Main logic handler
# -----------------------
def fitness_bot_backend(user_input, user_id="default_user"):
    user = get_user(user_id)

    # Combine context info (user profile)
    context = f"""
User info:
Weight: {user.get('weight')}
Height: {user.get('height')}
Age: {user.get('age')}
Gender: {user.get('gender')}
Requested services: {user.get('requested_services')}
"""

    # Get previous chat summary
    previous_chat = "\n".join([f"{c['query']}: {c['response']}" for c in user.get("last_chat", [])[-5:]])

    # Generate response using GPT-3.5-Turbo
    response = generate_response(user_input, context, previous_chat)

    # Save the conversation
    save_chat(user_id, user_input, response)

    return response
