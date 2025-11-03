import pandas as pd
from sklearn.preprocessing import OneHotEncoder
from sklearn.neighbors import NearestNeighbors

def train_model():
    # Load your real restaurant data
    df = pd.read_csv("data/restaurants.csv")

    # Drop rows with missing coordinates or names
    df = df.dropna(subset=["lat", "lon", "name"])

    # Fill missing cuisine with 'unknown'
    df["cuisine"] = df["cuisine"].fillna("unknown")

    # Select features for ML
    features = df[["cuisine", "takeaway", "outdoor_seating", "family_friendly", "amenity"]]

    # One-hot encode categorical features
    encoder = OneHotEncoder(handle_unknown='ignore')

    encoded = encoder.fit_transform(features)

    # Train KNN model
    model = NearestNeighbors(n_neighbors=5, metric="euclidean")
    model.fit(encoded)

    print("✅ ML model trained on", encoded.shape[0], "restaurants")
    return model, encoder, df

if __name__ == "__main__":
    model, encoder, df = train_model()
    print("🔍 Sample restaurant:", df.iloc[0]["name"])

    # ✅ Corrected sample input encoding
    sample_input = pd.DataFrame([{
        "cuisine": "indian",
        "takeaway": "yes",
        "outdoor_seating": "no",
        "family_friendly": "yes",
        "amenity": "restaurant"
    }])

    encoded_sample = encoder.transform(sample_input)
    print("📐 Encoded shape:", encoded_sample.shape)
