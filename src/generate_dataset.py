import pandas as pd
import random

random.seed(42)

restaurants = ["Restaurant", "Cafe", "Fast Food"]

data = []

for i in range(1, 1001):

    restaurant_id = f"R{random.randint(1, 50):03d}"

    day = random.choice([
        "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday"
    ])

    is_weekend = 1 if day in ["Saturday", "Sunday"] else 0

    # Weekend restaurants usually receive more orders
    base_orders = random.randint(80, 220)

    if is_weekend:
        base_orders += random.randint(30, 80)

    orders = base_orders

    # Meals prepared are slightly higher than expected orders
    meals_prepared = orders + random.randint(5, 60)

    previous_surplus = random.randint(5, 60)

    restaurant_type = random.choice(restaurants)

    # Events can increase customer demand
    event_day = random.choice([0, 0, 0, 1])

    if event_day == 1:
        orders += random.randint(20, 60)
        meals_prepared += random.randint(20, 70)

    temperature = random.randint(18, 40)

    # Create realistic surplus pattern
    surplus = (
        meals_prepared
        - int(orders * random.uniform(0.70, 0.90))
        + int(previous_surplus * 0.15)
    )

    if event_day == 1:
        surplus += random.randint(5, 20)

    if surplus < 0:
        surplus = 0

    data.append([
        restaurant_id,
        day,
        is_weekend,
        orders,
        meals_prepared,
        previous_surplus,
        restaurant_type,
        event_day,
        temperature,
        surplus
    ])


columns = [
    "restaurant_id",
    "day_of_week",
    "is_weekend",
    "orders",
    "meals_prepared",
    "previous_surplus",
    "restaurant_type",
    "event_day",
    "temperature",
    "surplus_meals"
]

df = pd.DataFrame(data, columns=columns)

df.to_csv(
    "dataset/food_surplus.csv",
    index=False
)

print("Dataset created successfully!")
print("Total records:", len(df))
print(df.head())