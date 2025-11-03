import os
import requests
import pandas as pd

def fetch_restaurants(lat, lon, radius_km=5):
    # Create data folder if missing
    os.makedirs("data", exist_ok=True)

    delta = radius_km / 111  # Approx degrees per km
    south = lat - delta
    north = lat + delta
    west = lon - delta
    east = lon + delta

    query = f"""
    [out:json];
    node["amenity"="restaurant"]({south},{west},{north},{east});
    out;
    """

    try:
        response = requests.post("https://overpass-api.de/api/interpreter", data={"data": query})
        response.raise_for_status()
        data = response.json()
    except Exception as e:
        print(f"❌ Error fetching data: {e}")
        return

    rows = []
    for r in data.get("elements", []):
        tags = r.get("tags", {})
        name = tags.get("name", "Unnamed")
        if not name or not r.get("lat") or not r.get("lon"):
            continue  # Skip incomplete entries

        rows.append({
            "name": name,
            "lat": r.get("lat"),
            "lon": r.get("lon"),
            "cuisine": tags.get("cuisine", "unknown"),
            "takeaway": tags.get("takeaway", "no"),
            "outdoor_seating": tags.get("outdoor_seating", "no"),
            "family_friendly": tags.get("family_friendly", "no"),
            "amenity": tags.get("amenity", "restaurant")
        })

    df = pd.DataFrame(rows).drop_duplicates()
    df.to_csv("data/restaurants.csv", index=False)
    print(f"✅ Saved {len(df)} restaurants to data/restaurants.csv")
    print(df.head(100))  # Preview first few rows

# Run it for Bengaluru
fetch_restaurants(lat=12.9716, lon=77.5946)
import pandas as pd

df = pd.read_csv("data/restaurants.csv")

print("✅ Total rows:", len(df))
print("🍽️ Unique cuisines:", df['cuisine'].nunique())
print("📊 Cuisine breakdown:\n", df['cuisine'].value_counts().head(10))

