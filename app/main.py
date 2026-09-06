from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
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

    restaurant_id: str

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

    # ----------------------------------------------
    # Distance Score
    # ----------------------------------------------

    distance_score = 1 / (1 + distance)


    # ----------------------------------------------
    # Capacity Score
    # ----------------------------------------------

    capacity_score = min(
        capacity / surplus,
        2
    ) / 2


    # ----------------------------------------------
    # Urgency Score
    # ----------------------------------------------

    urgency_weights = {
        "LOW": 0.5,
        "MEDIUM": 0.75,
        "HIGH": 1.0
    }

    urgency_score = urgency_weights.get(
        urgency,
        0.5
    )


    # ----------------------------------------------
    # Final Matching Score
    # ----------------------------------------------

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

    cursor.execute(
        "SELECT DATABASE()"
    )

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

    cursor = connection.cursor(
        dictionary=True
    )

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
def predict_food_surplus(
    data: RestaurantRequest
):

    # Convert Pydantic model to dictionary
    data = data.model_dump()

    # Run ML prediction
    result = predict_surplus(data)

    return result


# ==================================================
# SMART NGO MATCHING
# ==================================================

@app.post("/match-ngo")
def match_ngo(
    data: RestaurantRequest
):

    # Convert Pydantic model to dictionary
    data = data.model_dump()


    # ----------------------------------------------
    # STEP 1: Predict Food Surplus
    # ----------------------------------------------

    prediction = predict_surplus(data)

    surplus = prediction["predicted_surplus"]

    surplus_level = prediction["surplus_level"]


    # ----------------------------------------------
    # STEP 2: Get NGOs From MySQL
    # ----------------------------------------------

    connection = get_db_connection()

    cursor = connection.cursor(
        dictionary=True
    )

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


    # ----------------------------------------------
    # STEP 3: Find Suitable NGOs
    # ----------------------------------------------

    suitable_ngos = []

    for ngo in ngos:

        if ngo["capacity_meals"] >= surplus:

            ngo["matching_score"] = calculate_ngo_score(
                surplus,
                ngo["distance_km"],
                ngo["capacity_meals"],
                surplus_level
            )

            suitable_ngos.append(ngo)


    # ----------------------------------------------
    # STEP 4: No Suitable NGO
    # ----------------------------------------------

    if not suitable_ngos:

        connection.close()

        return {
            "predicted_surplus": float(surplus),
            "surplus_level": str(surplus_level),
            "best_ngo": None,
            "message": "No suitable NGO found"
        }


    # ----------------------------------------------
    # STEP 5: Select Best NGO
    # ----------------------------------------------

    best_ngo = max(
        suitable_ngos,
        key=lambda ngo: ngo["matching_score"]
    )


    # ----------------------------------------------
    # STEP 6: Create Donation Record
    # ----------------------------------------------

    donation_cursor = connection.cursor()

    donation_cursor.execute(
        """
        INSERT INTO donations
        (
            restaurant_id,
            ngo_id,
            surplus_meals,
            urgency_level,
            donation_status
        )
        VALUES
        (%s, %s, %s, %s, %s)
        """,
        (
            data["restaurant_id"],
            best_ngo["ngo_id"],
            float(surplus),
            str(surplus_level),
            "PENDING"
        )
    )

    connection.commit()

    donation_id = donation_cursor.lastrowid

    donation_cursor.close()
    connection.close()


    # ----------------------------------------------
    # STEP 7: Return Matching Result
    # ----------------------------------------------

    return {
        "donation_id": donation_id,
        "predicted_surplus": float(surplus),
        "surplus_level": str(surplus_level),
        "best_ngo": str(best_ngo["ngo_name"]),
        "distance_km": float(best_ngo["distance_km"]),
        "ngo_capacity": int(best_ngo["capacity_meals"]),
        "matching_score": round(
            float(best_ngo["matching_score"]),
            3
        ),
        "donation_status": "PENDING"
    }


# ==================================================
# GET ALL DONATIONS
# ==================================================

@app.get("/donations")
def get_donations():

    connection = get_db_connection()

    cursor = connection.cursor(
        dictionary=True
    )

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
def get_donation(
    donation_id: int
):

    connection = get_db_connection()

    cursor = connection.cursor(
        dictionary=True
    )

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

    # ----------------------------------------------
    # Allowed Statuses
    # ----------------------------------------------

    allowed_statuses = [
        "PENDING",
        "ACCEPTED",
        "PICKED_UP",
        "COMPLETED",
        "CANCELLED"
    ]


    # ----------------------------------------------
    # Validate Status
    # ----------------------------------------------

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


    # ----------------------------------------------
    # Connect Database
    # ----------------------------------------------

    connection = get_db_connection()

    cursor = connection.cursor()


    # ----------------------------------------------
    # Check Donation Exists
    # ----------------------------------------------

    cursor.execute(
        """
        SELECT donation_id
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


    # ----------------------------------------------
    # Update Status
    # ----------------------------------------------

    cursor.execute(
        """
        UPDATE donations
        SET donation_status = %s
        WHERE donation_id = %s
        """,
        (
            data.status,
            donation_id
        )
    )

    connection.commit()


    cursor.close()
    connection.close()


    # ----------------------------------------------
    # Return Response
    # ----------------------------------------------

    return {
        "donation_id": donation_id,
        "status": data.status,
        "message": "Donation status updated successfully"
    }