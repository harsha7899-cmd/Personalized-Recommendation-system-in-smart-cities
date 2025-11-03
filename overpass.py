import requests

def fetch_weekend_spots(lat=12.9716, lon=77.5946, radius_km=10):
    radius_deg = radius_km / 111.0
    south = lat - radius_deg
    north = lat + radius_deg
    west = lon - radius_deg
    east = lon + radius_deg

    query = f"""
    [out:json][timeout:25];
    (
      node["leisure"~"park|garden|playground|nature_reserve"]({south},{west},{north},{east});
      way["leisure"~"park|garden|playground|nature_reserve"]({south},{west},{north},{east});
      node["amenity"~"cafe|bar|pub|cinema|theatre|community_centre"]({south},{west},{north},{east});
      way["amenity"~"cafe|bar|pub|cinema|theatre|community_centre"]({south},{west},{north},{east});
      node["tourism"~"museum|attraction|zoo|gallery"]({south},{west},{north},{east});
      way["tourism"~"museum|attraction|zoo|gallery"]({south},{west},{north},{east});
    );
    out center;
    """

    response = requests.post("https://overpass-api.de/api/interpreter", data={"data": query})
    response.raise_for_status()
    data = response.json()

    spots = []
    for element in data.get("elements", []):
        tags = element.get("tags", {})
        spot = {
            "name": tags.get("name", "Unnamed"),
            "type": tags.get("leisure") or tags.get("amenity") or tags.get("tourism"),
            "lat": element.get("lat") or element.get("center", {}).get("lat"),
            "lon": element.get("lon") or element.get("center", {}).get("lon"),
            "tags": tags
        }
        spots.append(spot)

    return spots

# Run and print results
if __name__ == "__main__":
    spots = fetch_weekend_spots()
    print(f"✅ Found {len(spots)} weekend-friendly spots in Bangalore:\n")
    for spot in spots:
        print(f"- {spot['name']} ({spot['type']}) at {spot['lat']}, {spot['lon']}")
