from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Literal
import sys
import os
import mysql.connector
from pydantic import BaseModel, Field


# ==================================================
# IMPORT ML MODEL
# ==================================================

sys.path.append(
    os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "..",
            "src"
        )
    )
)

from predict import predict_surplus


# ==================================================
# FASTAPI APPLICATION
# ==================================================

app = FastAPI(
    title="FoodLink AI",
    description="AI-powered food surplus prediction and NGO matching system",
    version="1.0"
)

# ==================================================
# CORS CONFIGURATION
# ==================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================================================
# DATABASE CONFIGURATION
# ==================================================

from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME")
}

# ==================================================
# DATABASE CONNECTION
# ==================================================

def get_db_connection():

    try:

        connection = mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            database=DB_CONFIG["database"]
        )

        return connection

    except mysql.connector.Error as error:

        print("Database connection error:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to connect to database"
        )


# ==================================================
# RESTAURANT REQUEST MODEL
# ==================================================

class RestaurantRequest(BaseModel):

    restaurant_id: str = Field(
        ...,
        min_length=1
    )

    day_of_week: str

    is_weekend: int = Field(
        ...,
        ge=0,
        le=1
    )

    orders: int = Field(
        ...,
        ge=0
    )

    meals_prepared: int = Field(
        ...,
        ge=0
    )

    previous_surplus: int = Field(
        ...,
        ge=0
    )

    restaurant_type: str

    food_type: Literal["Veg", "Non-Veg", "Dairy", "Bakery", "General"]

    event_day: int = Field(
        ...,
        ge=0,
        le=1
    )

    temperature: float


# ==================================================
# DONATION STATUS MODEL
# ==================================================

class DonationStatusRequest(BaseModel):

    status: str


# ==================================================
# NGO MATCHING SCORE
# ==================================================

def calculate_ngo_score(
    surplus,
    distance,
    capacity,
    urgency
):

    distance_score = 1 / (1 + distance)

    capacity_score = min(
        capacity / surplus,
        2
    ) / 2

    urgency_weights = {
        "LOW": 0.5,
        "MEDIUM": 0.75,
        "HIGH": 1.0
    }

    urgency_score = urgency_weights.get(
        urgency,
        0.5
    )

    score = (
        0.4 * distance_score
        + 0.4 * capacity_score
        + 0.2 * urgency_score
    )

    return score


# ==================================================
# HOME
# ==================================================

@app.get("/")
def home():

    return {
        "message": "Welcome to FoodLink AI",
        "status": "API is running"
    }


# ==================================================
# DATABASE TEST
# ==================================================

@app.get("/database-test")
def database_test():

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT DATABASE()")
    result = cursor.fetchone()

    cursor.close()
    connection.close()

    return {
        "database": result[0],
        "status": "Database connected successfully"
    }


# ==================================================
# GET ALL NGOs
# ==================================================

@app.get("/ngos")
def get_ngos():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT
            ngo_id,
            ngo_name,
            distance_km,
            capacity_meals,
            food_type
        FROM ngos
        """
    )

    ngos = cursor.fetchall()

    cursor.close()
    connection.close()

    return {
        "total_ngos": len(ngos),
        "ngos": ngos
    }


# ==================================================
# FOOD SURPLUS PREDICTION
# ==================================================

@app.post("/predict")
def predict_food_surplus(data: RestaurantRequest):

    # food_type is used for NGO matching, not by the trained ML model.
    prediction_data = data.model_dump(exclude={"food_type"})

    return predict_surplus(prediction_data)


# ==================================================
# SMART NGO MATCHING
# ==================================================

@app.post("/match-ngo")
def match_ngo(data: RestaurantRequest):

    request_data = data.model_dump()

    # Validate that the restaurant exists before creating a donation.
    validation_connection = get_db_connection()
    validation_cursor = validation_connection.cursor()

    validation_cursor.execute(
        """
        SELECT restaurant_id
        FROM restaurants
        WHERE restaurant_id = %s
        """,
        (request_data["restaurant_id"],)
    )

    restaurant = validation_cursor.fetchone()
    validation_cursor.close()
    validation_connection.close()

    if restaurant is None:
        raise HTTPException(
            status_code=404,
            detail="Restaurant ID not found. Please enter a registered restaurant ID."
        )

    # The ML model was trained without food_type, so exclude it.
    prediction_data = data.model_dump(exclude={"food_type"})

    # STEP 1: Predict food surplus
    prediction = predict_surplus(prediction_data)

    surplus = prediction["predicted_surplus"]
    surplus_level = prediction["surplus_level"]

    # Do not search for an NGO or create a donation when there is no surplus.
    if surplus <= 0:
        return {
            "donation_id": None,
            "predicted_surplus": 0.0,
            "surplus_level": str(surplus_level),
            "best_ngo": None,
            "message": "No surplus food available for donation"
        }

    # STEP 2: Get NGOs from MySQL
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT
            ngo_id,
            ngo_name,
            distance_km,
            capacity_meals,
            food_type
        FROM ngos
        """
    )

    ngos = cursor.fetchall()
    cursor.close()

    # STEP 3: Filter by food compatibility and capacity.
    # An NGO with food_type='General' accepts every food category.
    requested_food_type = request_data["food_type"]

    suitable_ngos = []

    for ngo in ngos:

        accepts_food_type = (
            ngo["food_type"] == "General"
            or ngo["food_type"] == requested_food_type
        )

        has_enough_capacity = ngo["capacity_meals"] >= surplus

        if accepts_food_type and has_enough_capacity:

            ngo["matching_score"] = calculate_ngo_score(
                surplus,
                ngo["distance_km"],
                ngo["capacity_meals"],
                surplus_level
            )

            suitable_ngos.append(ngo)

    # STEP 4: No suitable NGO
    if not suitable_ngos:

        connection.close()

        return {
            "predicted_surplus": float(surplus),
            "surplus_level": str(surplus_level),
            "best_ngo": None,
            "message": "No suitable NGO found for this food type and surplus quantity"
        }

    # STEP 5: Select best NGO
    best_ngo = max(
        suitable_ngos,
        key=lambda ngo: ngo["matching_score"]
    )

    # STEP 6: Create donation record
    donation_cursor = connection.cursor()

    donation_cursor.execute(
        """
        INSERT INTO donations
        (
            restaurant_id,
            ngo_id,
            food_type,
            surplus_meals,
            urgency_level,
            donation_status
        )
        VALUES
        (%s, %s, %s, %s, %s, %s)
        """,
        (
            request_data["restaurant_id"],
            best_ngo["ngo_id"],
            request_data["food_type"],
            float(surplus),
            str(surplus_level),
            "PENDING"
        )
    )

    connection.commit()
    donation_id = donation_cursor.lastrowid

    donation_cursor.close()
    connection.close()

    # STEP 7: Return matching result
    return {
        "donation_id": donation_id,
        "predicted_surplus": float(surplus),
        "surplus_level": str(surplus_level),
        "best_ngo": str(best_ngo["ngo_name"]),
        "matched_food_type": best_ngo["food_type"],
        "distance_km": float(best_ngo["distance_km"]),
        "ngo_capacity": int(best_ngo["capacity_meals"]),
        "matching_score": round(
            float(best_ngo["matching_score"]),
            3
        ),
        "donation_status": "PENDING"
    }


# ==================================================
# ANALYTICS SUMMARY
# ==================================================

@app.get("/analytics/summary")
def get_analytics_summary():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        # Key donation and meal impact metrics.
        cursor.execute(
            """
            SELECT
                COUNT(*) AS total_donations,
                COALESCE(SUM(surplus_meals), 0) AS total_surplus_meals,
                COALESCE(
                    SUM(
                        CASE
                            WHEN donation_status = 'COMPLETED'
                            THEN surplus_meals
                            ELSE 0
                        END
                    ),
                    0
                ) AS meals_rescued
            FROM donations
            """
        )
        totals = cursor.fetchone()

        # Donation count grouped by current status.
        cursor.execute(
            """
            SELECT
                donation_status AS status,
                COUNT(*) AS donation_count
            FROM donations
            GROUP BY donation_status
            ORDER BY donation_status
            """
        )
        status_breakdown = cursor.fetchall()

        # Monthly donation and rescued-meal trend for the last six months.
        cursor.execute(
            """
            SELECT
                DATE_FORMAT(donation_time, '%Y-%m') AS month,
                COUNT(*) AS donation_count,
                COALESCE(SUM(surplus_meals), 0) AS surplus_meals,
                COALESCE(
                    SUM(
                        CASE
                            WHEN donation_status = 'COMPLETED'
                            THEN surplus_meals
                            ELSE 0
                        END
                    ),
                    0
                ) AS meals_rescued
            FROM donations
            WHERE donation_time >= DATE_SUB(
                DATE_FORMAT(CURDATE(), '%Y-%m-01'),
                INTERVAL 5 MONTH
            )
            GROUP BY DATE_FORMAT(donation_time, '%Y-%m')
            ORDER BY month
            """
        )
        monthly_trend = cursor.fetchall()

        # Food categories represented in donation records.
        cursor.execute(
            """
            SELECT
                food_type,
                COUNT(*) AS donation_count,
                COALESCE(SUM(surplus_meals), 0) AS surplus_meals
            FROM donations
            GROUP BY food_type
            ORDER BY donation_count DESC
            """
        )
        food_type_breakdown = cursor.fetchall()

        # NGOs with the highest number of donation records.
        cursor.execute(
            """
            SELECT
                n.ngo_name,
                COUNT(d.donation_id) AS donation_count,
                COALESCE(
                    SUM(
                        CASE
                            WHEN d.donation_status = 'COMPLETED'
                            THEN d.surplus_meals
                            ELSE 0
                        END
                    ),
                    0
                ) AS meals_rescued
            FROM ngos n
            LEFT JOIN donations d
                ON n.ngo_id = d.ngo_id
            GROUP BY n.ngo_id, n.ngo_name
            ORDER BY donation_count DESC, n.ngo_name
            LIMIT 5
            """
        )
        top_ngos = cursor.fetchall()

        return {
            "totals": totals,
            "status_breakdown": status_breakdown,
            "monthly_trend": monthly_trend,
            "food_type_breakdown": food_type_breakdown,
            "top_ngos": top_ngos
        }

    finally:
        cursor.close()
        connection.close()


# ==================================================
# GET ALL DONATIONS
# ==================================================

@app.get("/donations")
def get_donations():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT
            d.donation_id,
            d.restaurant_id,
            r.restaurant_name,
            d.ngo_id,
            n.ngo_name,
            d.food_type,
            d.surplus_meals,
            d.urgency_level,
            d.donation_status,
            d.donation_time
        FROM donations d
        LEFT JOIN restaurants r
            ON d.restaurant_id = r.restaurant_id
        LEFT JOIN ngos n
            ON d.ngo_id = n.ngo_id
        ORDER BY d.donation_id DESC
        """
    )

    donations = cursor.fetchall()

    cursor.close()
    connection.close()

    return {
        "total_donations": len(donations),
        "donations": donations
    }


# ==================================================
# GET SINGLE DONATION
# ==================================================

@app.get("/donations/{donation_id}")
def get_donation(donation_id: int):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT
            d.donation_id,
            d.restaurant_id,
            r.restaurant_name,
            d.ngo_id,
            n.ngo_name,
            d.surplus_meals,
            d.urgency_level,
            d.donation_status,
            d.donation_time
        FROM donations d
        LEFT JOIN restaurants r
            ON d.restaurant_id = r.restaurant_id
        LEFT JOIN ngos n
            ON d.ngo_id = n.ngo_id
        WHERE d.donation_id = %s
        """,
        (donation_id,)
    )

    donation = cursor.fetchone()

    cursor.close()
    connection.close()

    if donation is None:
        raise HTTPException(
            status_code=404,
            detail="Donation not found"
        )

    return donation


# ==================================================
# UPDATE DONATION STATUS
# ==================================================

@app.patch("/donations/{donation_id}/status")
def update_donation_status(
    donation_id: int,
    data: DonationStatusRequest
):

    allowed_statuses = [
        "PENDING",
        "ACCEPTED",
        "PICKED_UP",
        "COMPLETED",
        "CANCELLED"
    ]

    if data.status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail=(
                "Invalid donation status. "
                "Allowed values: "
                "PENDING, ACCEPTED, PICKED_UP, "
                "COMPLETED, CANCELLED"
            )
        )

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT donation_status
        FROM donations
        WHERE donation_id = %s
        """,
        (donation_id,)
    )

    donation = cursor.fetchone()

    if donation is None:
        cursor.close()
        connection.close()

        raise HTTPException(
            status_code=404,
            detail="Donation not found"
        )

    current_status = donation[0]

    allowed_transitions = {
        "PENDING": ["ACCEPTED", "CANCELLED"],
        "ACCEPTED": ["PICKED_UP", "CANCELLED"],
        "PICKED_UP": ["COMPLETED"],
        "COMPLETED": [],
        "CANCELLED": []
    }

    if data.status not in allowed_transitions[current_status]:
        cursor.close()
        connection.close()

        raise HTTPException(
            status_code=400,
            detail=(
                f"Cannot change donation status from {current_status} "
                f"to {data.status}"
            )
        )

    cursor.execute(
        """
        UPDATE donations
        SET donation_status = %s
        WHERE donation_id = %s
        """,
        (data.status, donation_id)
    )

    connection.commit()
    cursor.close()
    connection.close()

    return {
        "donation_id": donation_id,
        "status": data.status,
        "message": "Donation status updated successfully"
    }
