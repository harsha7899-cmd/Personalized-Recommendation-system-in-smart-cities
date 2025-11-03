from mlmodel import train_model
from geopy.distance import geodesic
import pandas as pd
import json
from pathlib import Path

# Load model, encoder, and data
model, encoder, df = train_model()

def load_or_create_ratings():
    ratings_file = Path('ratings.json')
    if not ratings_file.exists():
        with open(ratings_file, 'w') as f:
            json.dump({"ratings": {}}, f)
    
    with open(ratings_file, 'r') as f:
        return json.load(f)

def save_rating(restaurant_name, user_rating):
    ratings_data = load_or_create_ratings()
    
    # Initialize restaurant ratings if not exists
    if restaurant_name not in ratings_data["ratings"]:
        ratings_data["ratings"][restaurant_name] = {
            "total_ratings": 0,
            "sum_ratings": 0,
            "average_rating": 0
        }
    
    # Update ratings
    ratings_data["ratings"][restaurant_name]["total_ratings"] += 1
    ratings_data["ratings"][restaurant_name]["sum_ratings"] += user_rating
    ratings_data["ratings"][restaurant_name]["average_rating"] = (
        ratings_data["ratings"][restaurant_name]["sum_ratings"] / 
        ratings_data["ratings"][restaurant_name]["total_ratings"]
    )
    
    # Save updated ratings
    with open('ratings.json', 'w') as f:
        json.dump(ratings_data, f, indent=4)

def get_restaurant_rating(restaurant_name):
    ratings_data = load_or_create_ratings()
    if restaurant_name in ratings_data["ratings"]:
        return ratings_data["ratings"][restaurant_name]["average_rating"]
    return 3.0  # Default rating for new restaurants

def normalize_score(score, min_val, max_val):
    if max_val == min_val:
        return 1.0
    return (score - min_val) / (max_val - min_val)

def recommend_restaurants(lat, lon, cuisine, meal, style, max_results=10, max_distance_km=10, sort_by="combined"):
    # Build input vector from user preferences
    input_df = pd.DataFrame([{
        "cuisine": cuisine or "unknown",
        "takeaway": "yes" if style == "takeaway" else "no",
        "outdoor_seating": "yes" if style == "outdoor" else "no",
        "family_friendly": "yes" if style == "family" else "no",
        "amenity": "restaurant"
    }])

    # Encode input and find nearest neighbors
    encoded_input = encoder.transform(input_df)
    # Get more initial candidates to ensure we have enough after filtering
    indices = model.kneighbors(encoded_input, n_neighbors=min(len(df), max_results * 4), return_distance=False)[0]

    # Build recommendation list with both distance and ratings
    recommendations = []
    for idx in indices:
        row = df.iloc[idx]
        distance_km = geodesic((lat, lon), (row.lat, row.lon)).km
        
        # Skip restaurants that are too far away
        if distance_km > max_distance_km:
            continue
        
        # Get rating for the restaurant
        rating = get_restaurant_rating(row["name"])
        
        recommendations.append({
            "name": row["name"],
            "label": f"{meal.title()} option",
            "distance": round(distance_km, 1),
            "distance_str": f"{round(distance_km, 1)} km",
            "rating": round(rating, 1),
            "stars": "⭐" * int(round(rating)),  # Visual representation of rating
            "link": f"https://www.google.com/maps/search/?api=1&query={row['lat']},{row['lon']}"
        })

    # If we have too few recommendations after distance filtering, try increasing the distance
    if len(recommendations) < max_results:
        return recommend_restaurants(lat, lon, cuisine, meal, style, max_results, max_distance_km + 5)

    # Sort based on the specified criteria
    if sort_by == "rating":
        # Sort by rating only
        recommendations.sort(key=lambda x: x["rating"], reverse=True)
    else:
        # Calculate combined score (default behavior)
        for r in recommendations:
            # Distance score (0-1, higher is better)
            # Exponential decay for distance - closer places get much higher scores
            distance_score = max(0, 1 - (r["distance"] / max_distance_km))
            
            # Rating score (0-1, higher is better)
            # Linear scaling from 1-5 stars to 0-1 score
            rating_score = (r["rating"] - 1) / 4
            
            # Combined score with equal weights
            r["combined_score"] = (distance_score + rating_score) / 2
        
        # Sort by combined score
        recommendations.sort(key=lambda x: x["combined_score"], reverse=True)

    # Take top max_results after sorting
    recommendations = recommendations[:max_results]

    # Format the final output
    for r in recommendations:
        r["rating_display"] = f"{r['rating']}/5.0 {r['stars']}"  # Add stars to rating display
        r.pop("combined_score")
        r.pop("rating")
        r.pop("stars")
        r["distance"] = r.pop("distance_str")

    return {
        "location": "ML-powered",
        "meal_time": meal,
        "recommendations": recommendations
    }
