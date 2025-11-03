def is_outdoor(tags, spot_type):
    outdoor_keywords = ["park", "garden", "playground", "nature_reserve", "leisure", "natural", "surface"]
    return spot_type in outdoor_keywords or any(k in tags for k in outdoor_keywords)

def extract_features(spots):
    features = []
    for spot in spots:
        tags = spot.get("tags", {})
        spot_type = spot.get("type", "unknown").lower()

        # 🔹 Improved name extraction with fallback
        name = spot.get("name")
        if not name or name.strip().lower() == "unnamed":
            name = tags.get("name")
        if not name or name.strip().lower() == "unnamed":
            name = f"{spot_type.title()} near you"


        # 🔹 Robust location fallback
        lat = spot.get("lat") or spot.get("center", {}).get("lat")
        lon = spot.get("lon") or spot.get("center", {}).get("lon")

        # 🔹 Updated has_name logic
        has_name = not name.lower().startswith(spot_type.lower())

        features.append({
            "name": name,
            "type": spot_type,
            "lat": lat,
            "lon": lon,
            "tags": tags,
            "has_name": has_name,
            "is_outdoor": is_outdoor(tags, spot_type),
            "popularity_score": len(tags)
        })
    return features
