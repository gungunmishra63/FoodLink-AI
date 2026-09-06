import pandas as pd
import joblib


# Load trained model
model = joblib.load("models/food_surplus_model.pkl")


def get_surplus_level(surplus):

    if surplus <= 20:
        return "LOW"

    elif surplus <= 50:
        return "MEDIUM"

    else:
        return "HIGH"


def predict_surplus(restaurant_data):

    data = pd.DataFrame([restaurant_data])

    prediction = model.predict(data)[0]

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