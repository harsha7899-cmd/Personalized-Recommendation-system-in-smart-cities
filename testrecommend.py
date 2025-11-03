from recommend import recommend_restaurants

result = recommend_restaurants(
    lat=12.9716,
    lon=77.5946,
    cuisine="indian",
    meal="dinner",
    style="outdoor"
)

for r in result["recommendations"]:
    print(f"{r['name']} — {r['distance']} — {r['link']}")
