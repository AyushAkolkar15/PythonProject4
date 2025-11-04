from flask import Flask, render_template, request, redirect, url_for, flash, session
import requests

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ---------------------------
# ThingSpeak Configuration
# ---------------------------
THINGSPEAK_CHANNEL_ID = "3117457"
THINGSPEAK_API_KEY = "O1MK5ODEM3Z7SKTE"

# ---------------------------
# Temporary user database
# ---------------------------
users = {}

# ---------------------------
# Routes
# ---------------------------

@app.route('/')
def home_redirect():
    if 'username' in session:
        return redirect(url_for('index'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username in users and users[username] == password:
            session['username'] = username
            flash(f"Welcome back, {username}!", "success")
            return redirect(url_for('index'))
        else:
            flash("Invalid username or password.", "danger")

    return render_template("login.html")


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username in users:
            flash("Username already exists!", "danger")
        else:
            users[username] = password
            flash("Signup successful! Please log in.", "success")
            return redirect(url_for('login'))

    return render_template("signup.html")


@app.route('/logout')
def logout():
    session.pop('username', None)
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))


@app.route('/dashboard')
def index():
    if 'username' not in session:
        flash("Please log in to access the dashboard.", "danger")
        return redirect(url_for('login'))

    url = f"https://api.thingspeak.com/channels/{THINGSPEAK_CHANNEL_ID}/feeds.json?api_key={THINGSPEAK_API_KEY}&results=10"
    response = requests.get(url)

    try:
        data = response.json()
    except Exception as e:
        flash("Failed to parse ThingSpeak data.", "danger")
        print("Error parsing JSON:", e)
        data = {}

    # ✅ Check data type safety
    if not isinstance(data, dict):
        flash("Unexpected ThingSpeak response.", "warning")
        print("⚠️ ThingSpeak returned:", data)
        data = {}

    channel = data.get("channel", {})
    feeds = data.get("feeds", [])

    fields = []
    for i in range(1, 9):
        field_name = channel.get(f"field{i}")
        if field_name:
            field_data = [feed.get(f"field{i}") for feed in feeds if feed.get(f"field{i}") is not None]
            time_data = [feed.get("created_at") for feed in feeds if feed.get(f"field{i}") is not None]
            fields.append({
                "id": i,
                "name": field_name,
                "data": field_data,
                "time": time_data
            })

    return render_template("index.html", username=session['username'], fields=fields)


@app.route('/detail/<int:field_id>')
def detail(field_id):
    if 'username' not in session:
        flash("Please log in first.", "danger")
        return redirect(url_for('login'))

    url = f"https://api.thingspeak.com/channels/{THINGSPEAK_CHANNEL_ID}/feeds.json?api_key={THINGSPEAK_API_KEY}&results=50"
    response = requests.get(url)

    try:
        data = response.json()
    except Exception as e:
        flash("Failed to parse ThingSpeak data.", "danger")
        print("Error parsing JSON:", e)
        data = {}

    if not isinstance(data, dict):
        flash("Unexpected ThingSpeak response.", "warning")
        print("⚠️ ThingSpeak returned:", data)
        data = {}

    channel = data.get("channel", {})
    feeds = data.get("feeds", [])

    field_name = channel.get(f"field{field_id}", f"Field {field_id}")
    field_data = [feed.get(f"field{field_id}") for feed in feeds if feed.get(f"field{field_id}") is not None]
    time_data = [feed.get("created_at") for feed in feeds if feed.get(f"field{field_id}") is not None]

    return render_template("detail.html",
                           field_id=field_id,
                           field_name=field_name,
                           field_data=field_data,
                           time_data=time_data)


if __name__ == '__main__':
    app.run(debug=True)
