import json

def label_spot(spot):
    print(f"\n📍 {spot['name']} ({spot['type']}) at {spot['lat']}, {spot['lon']}")
    print("Tags:", spot.get("tags", {}))

    style = input("Style (comma-separated: outdoor, indoor, cultural, family, peaceful): ").strip().lower().split(",")
    activity = input("Activity (comma-separated: relaxing, walking, adventurous, festive): ").strip().lower().split(",")

    return {
        "name": spot["name"],
        "type": spot["type"],
        "lat": spot["lat"],
        "lon": spot["lon"],
        "style": [s.strip() for s in style if s.strip()],
        "activity": [a.strip() for a in activity if a.strip()]
    }

if __name__ == "__main__":
    from overpass import fetch_weekend_spots
    from feature import extract_features

    raw_spots = fetch_weekend_spots(lat=12.9716, lon=77.5946, radius_km=10)
    features = extract_features(raw_spots)

    labeled = []
    for i, spot in enumerate(features[:50]):  # Label first 50 spots
        labeled.append(label_spot(spot))

    with open("label.json", "w") as f:
        json.dump(labeled, f, indent=2)

    print("\n✅ Saved 50 labeled spots to labeled_weekend_spots.json")
