import requests

# ✅ Your Foursquare Service API Key
API_KEY = "TGCFNB3LQV0ELC222CC3U3JP5FDN1RUC4AXY0HXFF1GEZFKX"

# Set up headers for authentication
headers = {
    "Authorization": API_KEY
}

# Define search parameters
params = {
    "query": "restaurant",
    "ll": "12.9716,77.5946",  # Bengaluru coordinates
    "limit": 10
}

# Make the API request
try:
    response = requests.get("https://api.foursquare.com/v3/places/search", headers=headers, params=params)
    print("Status Code:", response.status_code)
    response.raise_for_status()
    data = response.json()

    results = data.get("results", [])
    if not results:
        print("No restaurants found.")
    else:
        print("\nTop Restaurants Near Bengaluru:\n")
        for place in results:
            name = place.get("name", "Unnamed")
            address = place.get("location", {}).get("formatted_address", "No address")
            print(f"- {name} ({address})")

except Exception as e:
    print("Error occurred:", e)
