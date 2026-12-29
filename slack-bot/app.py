from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
import os
import json
import urllib.parse
import urllib.request
from dotenv import load_dotenv
from handlers.message_handler import handle_direct_message

load_dotenv()

app = App(token=os.environ["SLACK_BOT_TOKEN"])

def _fetch_latest_score(slack_user_id: str):
    base = os.getenv("CLB_API_URL", "http://localhost:8000").rstrip("/")
    url = f"{base}/scores/user/{urllib.parse.quote(slack_user_id)}/latest"
    headers = {"Accept": "application/json"}
    token = os.getenv("CLB_API_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=3) as response:
        return json.load(response)


@app.message("load")
def show_load(message, say):
    user_id = message["user"]
    try:
        data = _fetch_latest_score(user_id)
    except Exception:
        say("I could not reach the Cognitive Load API right now. Please check your configuration and try again.")
        return
    if "score" not in data:
        say(f"Hi <@{user_id}>, your cognitive load score has not been computed yet.")
        return
    say(
        f"Hi <@{user_id}>, your current cognitive load score is "
        f"{float(data['score']):.1f}/100 ({data.get('alert_level', 'UNKNOWN')})."
    )

@app.message("break")
def suggest_break(message, say):
    say("Would you like me to block the next 30 minutes as a focus block on your calendar?")

@app.event("app_mention")
def handle_mention(event, say):
    say(f"Hello <@{event['user']}>! I'm the Cognitive Load Balancer. Ask me about your `load` or request a `break`.")

@app.message("")
def fallback(message, say):
    if message.get("channel_type") == "im":
        response = handle_direct_message(None, message["user"], message["text"])
        say(response)

if __name__ == "__main__":
    handler = SocketModeHandler(app, os.environ["SLACK_APP_TOKEN"])
    handler.start()