<div align="center">

![FoodLink AI — Predict. Connect. Rescue.](docs/images/foodlink-hero.svg)

# 🍱 FoodLink AI

### Predict. Connect. Rescue.

**An ML-powered food rescue prototype connecting restaurant surplus predictions with suitable NGO matches.**

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=flat-square&logo=react&logoColor=61DAFB)
![MySQL](https://img.shields.io/badge/MySQL-4479A1?style=flat-square&logo=mysql&logoColor=white)
![Project](https://img.shields.io/badge/Stage-Educational%20Prototype-blue?style=flat-square)

[**View repository**](https://github.com/gungunmishra63/FoodLink-AI) · [**Explore API code**](https://github.com/gungunmishra63/FoodLink-AI/tree/main/app) · [**View workflow**](docs/images/foodlink-workflow.svg) · [**Report an issue**](https://github.com/gungunmishra63/FoodLink-AI/issues)

</div>

---

## 🧭 Explore this project

| [Overview](#-overview) | [Features](#-key-features) | [ML approach](#-machine-learning) |
|---|---|---|
| [API reference](#-rest-api) | [Database design](#️-database-design) | [Frontend](#️-frontend) |
| [Setup guide](#️-how-to-run) | [Screenshots](#-application-screens) | [Roadmap](#-future-enhancements) |

---

## 🌍 Overview

Every day, restaurants, cafés and food businesses may prepare more food than they can sell.

At the same time, many organizations work with communities that need food.

**FoodLink AI bridges this gap.**

The system predicts the expected food surplus using Machine Learning and then identifies the most suitable NGO based on:

- 📍 Distance
- 🍱 Required food capacity
- 🚨 Surplus urgency
- 🤝 Matching score

The platform also stores donation records in MySQL and provides a dashboard to track donation status.

---

## 💡 Problem Statement

Food wastage is a major challenge in the food service industry.

Restaurants often have difficulty predicting how much food will remain unsold. Even when surplus food is available, finding a suitable organization quickly can be difficult.

### FoodLink AI provides a simple workflow:

```text
Restaurant Data
      ↓
Machine Learning Prediction
      ↓
Surplus Level
      ↓
NGO Matching
      ↓
Donation Created
      ↓
Pickup & Completion Tracking
```

---

# 🚀 Key Features

### 🤖 1. AI-Based Food Surplus Prediction

The system predicts the number of surplus meals using restaurant and operational information such as:

- Day of week
- Weekend/weekday
- Orders
- Meals prepared
- Previous surplus
- Restaurant type
- Event day
- Temperature

The current prototype uses **Linear Regression** as the selected model.

---

### 📊 2. Surplus Classification

The predicted surplus is converted into an urgency level:

```text
LOW
MEDIUM
HIGH
```

This helps prioritize food rescue operations.

---

### 🤝 3. Intelligent NGO Matching

FoodLink AI calculates an NGO matching score using:

- Distance
- NGO capacity
- Surplus quantity
- Urgency level

The NGO with the highest suitable score is selected.

---

### 🗄️ 4. MySQL Database

The backend stores:

- Restaurants
- NGOs
- Donations
- Donation status
- Donation timestamps

---

### 📦 5. Donation Tracking

Each donation can move through the following workflow:

```text
PENDING
   ↓
ACCEPTED
   ↓
PICKED_UP
   ↓
COMPLETED
```

A donation can also be marked as:

```text
CANCELLED
```

---

### 📈 6. Dashboard

The React dashboard provides:

- Total donations
- Pending donations
- Accepted donations
- Completed donations
- Donation history
- NGO information
- Donation status updates

---

# 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React.js |
| Backend | FastAPI |
| Programming | Python |
| Machine Learning | Scikit-learn |
| Data Processing | Pandas, NumPy |
| Database | MySQL |
| API Testing | Swagger UI |
| Environment | Python dotenv |
| Development | VS Code |
| Version Control | Git & GitHub |

---

# 🧠 Machine Learning

## Dataset

The current project uses a **synthetic dataset** created specifically for prototyping the FoodLink AI prediction workflow.

Dataset contains:

```text
1000 records
10 columns
```

### Features

```text
restaurant_id
day_of_week
is_weekend
orders
meals_prepared
previous_surplus
restaurant_type
event_day
temperature
surplus_meals
```

### Target

```text
surplus_meals
```

The model learns the relationship between restaurant activity and expected surplus meals.

---

# 📊 Model Performance

Several regression approaches were evaluated during experimentation.

The selected model for the current prototype is:

## 🏆 Linear Regression

Evaluation results:

| Metric | Score |
|---|---:|
| MAE | 10.41 |
| RMSE | 13.09 |
| R² Score | 0.73 |

### Interpretation

**MAE = 10.41**

The model's predictions differ from actual surplus values by about 10.41 meals on average.

**RMSE = 13.09**

This measures prediction error while giving greater weight to larger errors.

**R² = 0.73**

The model explains approximately 73% of the variance in the target for the evaluated test data.

> Note: Since the current dataset is synthetic, these metrics demonstrate the prototype's ML workflow rather than real-world food-waste prediction performance.

---

# 🧪 Example Prediction

Example model prediction:

```text
FoodLink AI Prediction
----------------------
Predicted Surplus: 78.17 meals
Surplus Level: HIGH
```

This prediction is then passed to the NGO matching system.

---

# 🤝 NGO Matching Algorithm

FoodLink AI calculates a matching score using three major factors:

### Distance Score

```python
distance_score = 1 / (1 + distance)
```

A closer NGO receives a higher score.

### Capacity Score

```python
capacity_score = min(capacity / surplus, 2) / 2
```

NGOs with sufficient capacity receive a better score.

### Urgency Weight

```python
LOW = 0.5
MEDIUM = 0.75
HIGH = 1.0
```

### Final Matching Score

```python
final_score = (
    0.4 * distance_score
    + 0.4 * capacity_score
    + 0.2 * urgency_score
)
```

The system selects the NGO with the highest score among NGOs having enough capacity for the predicted surplus.

---

# 🔌 REST API

The FastAPI backend exposes the following endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API status |
| GET | `/database-test` | Test MySQL connection |
| GET | `/ngos` | Get available NGOs |
| POST | `/predict` | Predict food surplus |
| POST | `/match-ngo` | Predict surplus and match NGO |
| GET | `/donations` | Get donation history |
| GET | `/donations/{id}` | Get specific donation |
| PATCH | `/donations/{id}/status` | Update donation status |

---

# 🧩 Important API Flow

## 1. Predict Surplus

```http
POST /predict
```

Example request:

```json
{
  "restaurant_id": "R025",
  "day_of_week": "Friday",
  "is_weekend": 0,
  "orders": 250,
  "meals_prepared": 330,
  "previous_surplus": 55,
  "restaurant_type": "Restaurant",
  "event_day": 1,
  "temperature": 31.5
}
```

Example response:

```json
{
  "predicted_surplus": 78.17,
  "surplus_level": "HIGH"
}
```

---

# 🤝 NGO Matching API

```http
POST /match-ngo
```

The endpoint:

```text
1. Receives restaurant information
2. Predicts surplus
3. Determines urgency
4. Fetches NGOs from MySQL
5. Filters NGOs based on capacity
6. Calculates matching scores
7. Selects the best NGO
8. Creates a donation record
9. Returns donation details
```

Example response structure:

```json
{
  "predicted_surplus": 78.17,
  "surplus_level": "HIGH",
  "matched_ngo": "Care & Share",
  "distance_km": 3.2,
  "capacity_meals": 150,
  "matching_score": 0.679,
  "donation_status": "PENDING"
}
```

---

# 🗃️ Database Design

FoodLink AI uses MySQL with three primary tables:

```text
┌───────────────┐
│  restaurants  │
└───────┬───────┘
        │
        │ restaurant_id
        ↓
┌───────────────┐
│   donations   │
└───────┬───────┘
        │
        │ ngo_id
        ↓
┌───────────────┐
│      ngos     │
└───────────────┘
```

### Restaurants

Stores restaurant information.

```text
restaurant_id
restaurant_name
restaurant_type
location
```

### NGOs

Stores NGO matching information.

```text
ngo_id
ngo_name
distance_km
capacity_meals
food_type
```

### Donations

Stores donation transactions.

```text
donation_id
restaurant_id
ngo_id
surplus_meals
urgency_level
donation_status
donation_time
```

---

# 🖥️ Frontend

The frontend is built using **React.js**.

### Main sections

```text
FoodLink AI
│
├── Predict
│   └── Restaurant Input Form
│
└── Dashboard
    ├── Total Donations
    ├── Pending
    ├── Accepted
    ├── Completed
    └── Donation History
```

The frontend communicates with the FastAPI backend using HTTP requests.

Example:

```javascript
const response = await fetch(
  "http://127.0.0.1:8000/match-ngo",
  {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(formData)
  }
);
```

---

# ⚙️ Project Structure

```text
FoodLink-AI/
│
├── app/
│   └── main.py
│
├── dataset/
│   └── food_surplus.csv
│
├── models/
│   └── food_surplus_model.pkl
│
├── notebooks/
│   └── food_surplus_analysis.ipynb
│
├── src/
│   ├── generate_dataset.py
│   └── predict.py
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── index.css
│   ├── package.json
│   └── vite.config.js
│
├── database.sql
├── requirements.txt
├── .gitignore
└── .env
```

> `.env` is intentionally excluded from GitHub using `.gitignore`.

---

# 🔐 Environment Configuration

Create a `.env` file in the project root:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=YOUR_MYSQL_PASSWORD
DB_NAME=foodlink_ai
```

The application loads database credentials using:

```python
from dotenv import load_dotenv
import os

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME")
}
```

### 🔒 Security

Never commit the `.env` file to GitHub.

The project `.gitignore` contains:

```gitignore
.env
__pycache__/
*.pyc
node_modules/
dist/
```

---

# ▶️ How to Run

## 1. Clone Repository

```bash
git clone https://github.com/gungunmishra63/FoodLink-AI.git
cd FoodLink-AI
```

---

## 2. Create Python Virtual Environment

### Windows

```bash
python -m venv venv
```

Activate:

```bash
venv\Scripts\activate
```

---

## 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Configure MySQL

Create the database:

```sql
CREATE DATABASE foodlink_ai;
```

Then execute:

```text
database.sql
```

Make sure MySQL is running.

---

## 5. Configure `.env`

Create `.env` in the project root:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=YOUR_MYSQL_PASSWORD
DB_NAME=foodlink_ai
```

---

# 🚀 Start Backend

From the project root:

```bash
uvicorn app.main:app --reload
```

Backend:

```text
http://127.0.0.1:8000
```

---

# 📚 Swagger API Documentation

Once the backend is running, open:

```text
http://127.0.0.1:8000/docs
```

FastAPI automatically provides interactive API documentation through Swagger UI.

You can test:

```text
/predict
/match-ngo
/ngos
/donations
```

directly from the browser.

---

# 💻 Start Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

The Vite development server will provide the frontend URL, for example:

```text
http://localhost:5174/
```

---

# 🔄 Complete System Workflow

```text
                  ┌──────────────────┐
                  │    Restaurant    │
                  └────────┬─────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │ Restaurant Details  │
                └──────────┬──────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │   ML Prediction     │
                │  Surplus Meals      │
                └──────────┬──────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │  Urgency Detection  │
                │ LOW/MEDIUM/HIGH     │
                └──────────┬──────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │   NGO Matching      │
                │ Distance + Capacity │
                │ + Urgency           │
                └──────────┬──────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │ Donation Created    │
                └──────────┬──────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │ Donation Tracking   │
                │ PENDING → ACCEPTED  │
                │ → PICKED_UP         │
                │ → COMPLETED         │
                └─────────────────────┘
```

---

# 🎯 Example Use Case

Imagine a restaurant has:

```text
Orders              : 250
Meals Prepared      : 330
Previous Surplus    : 55
Event Day           : Yes
Temperature         : 31.5°C
```

FoodLink AI predicts:

```text
Predicted Surplus: 78.17 meals
Surplus Level: HIGH
```

The system then checks available NGOs and selects a suitable NGO based on its matching score.

Example:

```text
NGO                : Care & Share
Distance           : 3.2 km
Capacity           : 150 meals
Matching Score     : 0.679
Status             : PENDING
```

A donation record is then created in MySQL.

---

## 📸 Product workflow

The following visual summarizes the implemented prototype flow from restaurant inputs to donation tracking.

![FoodLink AI workflow](docs/images/foodlink-workflow.svg)

| Experience | What the user does |
|---|---|
| **Surplus prediction** | Enters restaurant and operational details to estimate surplus meals. |
| **NGO matching** | Reviews the suggested NGO based on distance, capacity, and urgency. |
| **Donation tracking** | Follows a donation through pending, accepted, picked-up, and completed states. |
| **API exploration** | Uses FastAPI Swagger UI at `/docs` to test available endpoints. |

> **UI screenshots:** The repository currently does not contain verified application screenshots. Add genuine captures from the running frontend and Swagger UI under `docs/images/` when available; avoid using mock screenshots as product evidence.


---

# 🔮 Future Enhancements

The current version is a functional prototype. Future improvements can include:

- 🌐 Real-time location-based NGO discovery
- 🗺️ Google Maps / OpenStreetMap integration
- 📍 GPS-based distance calculation
- 🔔 Real-time notifications
- 📱 Mobile application
- 🧠 Advanced ML models such as XGBoost
- 📈 Better demand forecasting
- 🥗 Food-type compatibility matching
- 🕒 Pickup-time optimization
- ☁️ Cloud deployment
- 🔐 JWT-based authentication
- 👥 Separate restaurant and NGO accounts
- 📊 Advanced analytics
- 🌱 Food-waste reduction impact tracking

---

# 🧠 Learning Outcomes

Through this project, I worked with:

- Machine Learning regression
- Dataset generation and exploratory data analysis
- Model evaluation
- Model serialization using Pickle
- FastAPI REST API development
- Pydantic validation
- MySQL database integration
- React frontend development
- API integration between React and FastAPI
- CORS configuration
- Environment variable management
- Git & GitHub
- End-to-end application workflow

---

# 👩‍💻 Author

### Gungun Mishra

🎓 MCA Student @ JECRC University  
💻 Interested in AI, Machine Learning & Web Development  
📍 Jaipur, India

---

# ⭐ Project Vision

FoodLink AI aims to turn **food surplus into food support** by connecting prediction with action.

> **Predict. Connect. Rescue.**

If you find this project interesting, consider giving it a ⭐ on GitHub!

---

## 📄 License

This project is developed for educational and portfolio purposes.
