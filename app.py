from flask import Flask, render_template, request, jsonify
from bot import fitness_bot_backend, get_user
from tinydb import TinyDB, Query

app = Flask(__name__)
db = TinyDB("db.json")
User = Query()

# -----------------------
# Home route
# -----------------------
@app.route('/')
def index():
    return render_template('index.html')

# -----------------------
# Chat endpoint
# -----------------------
@app.route('/ask', methods=['POST'])
def ask():
    data = request.get_json()
    user_input = data.get("message")
    user_id = data.get("user_id", "default_user")
    response = fitness_bot_backend(user_input, user_id)
    return jsonify({"response": response})

# -----------------------
# Start conversation
# -----------------------
@app.route('/start', methods=['POST'])
def start():
    user_id = request.get_json().get("user_id", "default_user")
    user = get_user(user_id)
    if not user.get("requested_services"):
        response = "Hi! I am FitGenie, your personal fitness assistant. What kind of help do you need today? (Workout, Diet, Motivation, BMI, Water, Maintenance Calories)"
    else:
        response = "Welcome back! Ask me anything about your fitness goals or type 'help' for guidance."
    return jsonify({"response": response})

# -----------------------
# Reset user data
# -----------------------
@app.route('/reset', methods=['POST'])
def reset():
    user_id = request.get_json().get("user_id", "default_user")
    db.remove(User.user_id == user_id)
    return jsonify({"response": "⚡ Your data has been reset! Let's start fresh."})

# -----------------------
# Run Flask app
# -----------------------
if __name__ == '__main__':
    app.run(debug=True)
