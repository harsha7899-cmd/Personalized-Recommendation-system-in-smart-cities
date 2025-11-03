import json
import pandas as pd
from feature import extract_features
from overpass import fetch_weekend_spots
from train import style_model, activity_model, mlb_style, mlb_activity  # from your training script

# 🔹 Step 1: Fetch all weekend spots
raw_spots = fetch_weekend_spots(lat=12.9716, lon=77.5946, radius_km=10)
features = extract_features(raw_spots)

# 🔹 Step 2: Prepare input features for prediction
df = pd.DataFrame(features)
X = pd.get_dummies(df[["type"]])
X["has_name"] = df["has_name"]
X["is_outdoor"] = df["is_outdoor"]
X["popularity_score"] = df["popularity_score"]

# 🔹 Step 3: Align features with training columns
with open("feature_columns.json") as f:
    expected_cols = json.load(f)

# Add missing columns with default value 0
for col in expected_cols:
    if col not in X.columns:
        X[col] = 0

# Drop extra columns not seen during training
X = X[expected_cols]

# 🔹 Step 4: Predict style and activity
style_preds = style_model.predict(X)
activity_preds = activity_model.predict(X)

# 🔹 Step 5: Decode predictions
style_labels = mlb_style.inverse_transform(style_preds)
activity_labels = mlb_activity.inverse_transform(activity_preds)

# 🔹 Step 6: Attach predictions to each spot
enriched = []
for i, spot in enumerate(features):
    # Reapply fallback name logic to ensure clean output
    name = spot.get("name")
    if not name or name.strip().lower() == "unnamed":
        name = spot.get("tags", {}).get("name")
    if not name or name.strip().lower() == "unnamed":
        name = f"{spot['type'].title()} near you"
    spot["name"] = name

    spot["style"] = list(style_labels[i])
    spot["activity"] = list(activity_labels[i])
    enriched.append(spot)

# 🔹 Step 7: Save enriched data
with open("weekend_spots_enriched.json", "w") as f:
    json.dump(enriched, f, indent=2)

print(f"✅ Saved {len(enriched)} enriched weekend spots with predicted style and activity.")
