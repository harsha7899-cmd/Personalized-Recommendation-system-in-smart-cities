from flask import Flask, render_template, request, redirect, url_for
import json, os
from datetime import datetime
from recommend import recommend_restaurants

app = Flask(__name__)

# Mood mapping
mood_map = {
    "chill": {"style": "outdoor", "cuisine": "continental", "emoji": "🧘", "description": "You deserve a breezy vibe and a cozy seat."},
    "celebration": {"style": "family", "cuisine": "indian", "emoji": "🎉", "description": "Let’s make it festive with bold flavors and group-friendly spots."},
    "comfort": {"style": "indoor", "cuisine": "chinese", "emoji": "🍜", "description": "Warm flavors, soft lighting, and a hug in every bite."},
    "adventurous": {"style": "takeaway", "cuisine": "thai", "emoji": "🌶️", "description": "Time to explore something bold and unexpected!"}
}

def save_user_preferences(username, new_prefs):
    if not os.path.exists("user_data.json"):
        with open("user_data.json", "w") as f:
            json.dump({}, f)
    with open("user_data.json", "r+") as f:
        data = json.load(f)
        existing = data.get(username, {})
        existing["notifications"] = existing.get("notifications", [])
        if "mood" in new_prefs:
            mood_history = existing.get("mood_history", [])
            mood_history.append({"mood": new_prefs["mood"], "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")})
            existing["mood_history"] = mood_history
        for key, value in new_prefs.items():
            existing[key] = value
        data[username] = existing
        f.seek(0)
        json.dump(data, f, indent=2)
        f.truncate()

def load_user_preferences(username):
    if not os.path.exists("user_data.json"):
        return {}
    with open("user_data.json") as f:
        data = json.load(f)
        return data.get(username, {})

def add_notification(username, message):
    data = load_user_preferences(username)
    notifications = data.get("notifications", [])
    notifications.append({"message": message, "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")})
    data["notifications"] = notifications
    save_user_preferences(username, data)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/explore")
def explore():
    return render_template("explore.html")

@app.route("/favorites")
def favorites():
    username = "saija"
    data = load_user_preferences(username)
    return render_template("favorites.html", favorites=data.get("favorites", []))

@app.route("/remove_favorite", methods=["POST"])
def remove_favorite():
    username = "saija"
    fav_id = request.form.get("fav_id")
    data = load_user_preferences(username)
    favorites = data.get("favorites", [])
    updated_favs = [f for f in favorites if str(f.get("id", "")) != str(fav_id)]
    data["favorites"] = updated_favs
    save_user_preferences(username, data)
    return redirect(url_for("favorites"))

@app.route("/add_favorite", methods=["POST"])
def add_favorite():
    username = "saija"
    fav_id = request.form.get("fav_id")
    name = request.form.get("name")
    location = request.form.get("location")
    style = request.form.get("style")

    if fav_id and name:
        saved = load_user_preferences(username)
        favorites = saved.get("favorites", [])
        if not any(f["id"] == fav_id for f in favorites):
            favorites.append({
                "id": fav_id,
                "name": name,
                "location": location,
                "style": style
            })
            saved["favorites"] = favorites
            save_user_preferences(username, saved)
            add_notification(username, f"Added {name} to your favorites!")
    return redirect(url_for("restaurants"))

@app.route("/notifications", methods=["GET", "POST"])
def notifications():
    username = "saija"
    data = load_user_preferences(username)
    notes = data.get("notifications", [])
    mood_filter = request.form.get("mood")
    location_filter = request.form.get("location")
    if mood_filter:
        notes = [n for n in notes if mood_filter.lower() in n["message"].lower()]
    if location_filter:
        notes = [n for n in notes if location_filter.lower() in n["message"].lower()]
    return render_template("notifications.html", notifications=notes, mood_filter=mood_filter, location_filter=location_filter)

@app.route("/restaurants", methods=["GET", "POST"])
def restaurants():
    username = "saija"
    saved = load_user_preferences(username)
    recommendations = []
    if request.method == "POST":
        lat = 12.9716
        lon = 77.5946
        cuisine = request.form["cuisine"]
        meal = request.form["meal"]
        style = request.form["style"]
        prefs = {"cuisine": cuisine, "style": style, "meal": meal, "last_location": [lat, lon]}
        save_user_preferences(username, prefs)

        # ✅ Pass max_results to get 10 recommendations
        result = recommend_restaurants(lat, lon, cuisine, meal, style, max_results=10)
        recommendations = result["recommendations"]

        for r in recommendations:
            r["id"] = f"{r['name']}_{r['label']}".replace(" ", "_")

        add_notification(username, f"Found {len(recommendations)} new places for {cuisine} {meal}!")

    favorites = saved.get("favorites", [])
    return render_template("restaurants.html", saved=saved, recommendations=recommendations, favorites=favorites, mood_map=mood_map, from_mood=False)

@app.route("/mood", methods=["GET", "POST"])
def mood():
    username = "saija"
    saved = load_user_preferences(username)
    if request.method == "POST":
        mood = request.form.get("mood")
        if mood and mood in mood_map:
            prefs = mood_map[mood].copy()
            prefs["mood"] = mood
            mood_entry = {"mood": mood, "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")}
            mood_history = saved.get("mood_history", [])
            mood_history.append(mood_entry)
            prefs["mood_history"] = mood_history
            save_user_preferences(username, prefs)
            add_notification(username, f"New {prefs['style']} spots coming your way!")
            return redirect(url_for("restaurants"))
    return render_template("mood.html", mood_map=mood_map)

@app.route("/mood_history")
def mood_history():
    username = "saija"
    saved = load_user_preferences(username)
    history = saved.get("mood_history", [])
    return render_template("mood_history.html", history=history)

@app.route("/weekend", methods=["GET", "POST"])
def weekend():
    selected_type = None
    selected_style = None
    selected_activity = None
    filtered_spots = []

    if request.method == "POST":
        selected_type = request.form["spot_type"]
        selected_style = request.form.get("style")
        selected_activity = request.form.get("activity")
        lat = 12.9716
        lon = 77.5946

        try:
            with open("weekend_spots_enriched.json") as f:
                all_spots = json.load(f)
        except Exception as e:
            print("❌ Failed to load weekend_spots_enriched.json:", e)
            all_spots = []

        def is_nearby(spot):
            return abs(spot["lat"] - lat) <= 0.2 and abs(spot["lon"] - lon) <= 0.2

        nearby_spots = [s for s in all_spots if is_nearby(s)]

        filtered_spots = [
            s for s in nearby_spots
            if (not selected_type or s.get("type", "").strip().lower() == selected_type.strip().lower())
            and (not selected_style or selected_style in s.get("style", []))
            and (not selected_activity or selected_activity in s.get("activity", []))
        ]

        if not filtered_spots:
            filtered_spots = nearby_spots

        filtered_spots = sorted(filtered_spots, key=lambda s: s.get("popularity_score", 0), reverse=True)[:10]

    return render_template("weekend.html", spots=filtered_spots, selected_type=selected_type, selected_style=selected_style, selected_activity=selected_activity)

if __name__ == "__main__":
    app.run(debug=True)
