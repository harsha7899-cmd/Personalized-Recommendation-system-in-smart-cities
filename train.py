import json
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.model_selection import train_test_split
from sklearn.multioutput import MultiOutputClassifier

# 🔹 Load labeled data
with open("label.json") as f:
    labeled = json.load(f)

# 🔹 Convert to DataFrame
df = pd.DataFrame(labeled)

# 🔹 Encode features
X = pd.get_dummies(df[["type"]])
X["has_name"] = df["name"] != "Unnamed"
X["is_outdoor"] = df.get("is_outdoor", True)  # fallback if missing

# 🔹 Save feature columns for prediction alignment
feature_columns = list(X.columns)
with open("feature_columns.json", "w") as f:
    json.dump(feature_columns, f)

# 🔹 Encode multi-label targets
mlb_style = MultiLabelBinarizer()
mlb_activity = MultiLabelBinarizer()

Y_style = mlb_style.fit_transform(df["style"])
Y_activity = mlb_activity.fit_transform(df["activity"])

# 🔹 Train classifiers
X_train, X_test, Y_style_train, Y_style_test = train_test_split(X, Y_style, test_size=0.2, random_state=42)
X_train2, X_test2, Y_act_train, Y_act_test = train_test_split(X, Y_activity, test_size=0.2, random_state=42)

style_model = MultiOutputClassifier(RandomForestClassifier(n_estimators=100, random_state=42))
activity_model = MultiOutputClassifier(RandomForestClassifier(n_estimators=100, random_state=42))

style_model.fit(X_train, Y_style_train)
activity_model.fit(X_train2, Y_act_train)

print("✅ Models trained successfully!")
