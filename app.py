from flask import Flask, redirect, request, session, render_template, url_for
import requests
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = "super_secret_key_change_this"

CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
REDIRECT_URI = os.getenv("REDIRECT_URI")

# ✅ Correct V2 Endpoints
AUTH_URL = "https://anypoint.mulesoft.com/accounts/api/v2/oauth2/authorize"
TOKEN_URL = "https://anypoint.mulesoft.com/accounts/api/v2/oauth2/token"
USERINFO_URL = "https://anypoint.mulesoft.com/accounts/api/profile"

@app.route("/")
def home():
    if "user" in session:
        return f"""
        <h2>Welcome {session['user'].get('firstName')}</h2>
        <p>Email: {session['user'].get('email')}</p>
        <a href='/logout'>Logout</a>
        """
    return render_template("home.html")

@app.route("/login")
def login():
    auth_redirect = (
        f"{AUTH_URL}?"
        f"response_type=code&"
        f"client_id={CLIENT_ID}&"
        f"redirect_uri={REDIRECT_URI}&"
        f"scope=openid%20profile%20email"
    )
    return redirect(auth_redirect)

@app.route("/callback")
def callback():
    code = request.args.get("code")

    if not code:
        return "Authorization failed. No code received."

    # Exchange code for token
    token_response = requests.post(
        TOKEN_URL,
        data={
            "grant_type": "authorization_code",
            "code": code,
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "redirect_uri": REDIRECT_URI,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )

    if token_response.status_code != 200:
        return f"Token error: {token_response.text}"

    token_json = token_response.json()
    access_token = token_json.get("access_token")

    if not access_token:
        return "No access token received."

    # Fetch user profile
    user_response = requests.get(
        USERINFO_URL,
        headers={"Authorization": f"Bearer {access_token}"}
    )

    if user_response.status_code != 200:
        return f"User info error: {user_response.text}"

    session["user"] = user_response.json()

    return redirect(url_for("home"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(port=5000, debug=True)
