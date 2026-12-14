from pathlib import Path

import joblib
import pandas as pd


# Resolve the model path from this file, not from the terminal's current directory.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / "models" / "food_surplus_model.pkl"

if not MODEL_PATH.is_file():
    raise FileNotFoundError(
        f"Trained model not found at: {MODEL_PATH}. "
        "Make sure models/food_surplus_model.pkl exists in the project."
    )

# Load trained model
model = joblib.load(MODEL_PATH)


def get_surplus_level(surplus):

    if surplus <= 20:
        return "LOW"

    elif surplus <= 50:
        return "MEDIUM"

    else:
        return "HIGH"


def predict_surplus(restaurant_data):

    data = pd.DataFrame([restaurant_data])

    prediction = float(model.predict(data)[0])

    # Surplus meals cannot be negative.
    prediction = max(0.0, prediction)

    level = get_surplus_level(prediction)

    return {
        "predicted_surplus": round(prediction, 2),
        "surplus_level": level
    }


if __name__ == "__main__":

    sample_data = {
        "restaurant_id": "R025",
        "day_of_week": "Saturday",
        "is_weekend": 1,
        "orders": 180,
        "meals_prepared": 220,
        "previous_surplus": 25,
        "restaurant_type": "Restaurant",
        "event_day": 0,
        "temperature": 30
    }

    result = predict_surplus(sample_data)

    print("FoodLink AI Prediction")
    print("----------------------")
    print("Predicted Surplus:",
          result["predicted_surplus"],
          "meals")
    print("Surplus Level:",
          result["surplus_level"])
