CREATE DATABASE IF NOT EXISTS foodlink_ai;

USE foodlink_ai;


-- =========================================
-- RESTAURANTS TABLE
-- =========================================

CREATE TABLE IF NOT EXISTS restaurants (
    restaurant_id VARCHAR(10) PRIMARY KEY,
    restaurant_name VARCHAR(100),
    restaurant_type VARCHAR(50),
    location VARCHAR(150)
);


-- =========================================
-- NGOS TABLE
-- =========================================

CREATE TABLE IF NOT EXISTS ngos (
    ngo_id INT AUTO_INCREMENT PRIMARY KEY,
    ngo_name VARCHAR(100) NOT NULL,
    distance_km FLOAT NOT NULL,
    capacity_meals INT NOT NULL,
    food_type VARCHAR(50) DEFAULT 'General'
);


-- =========================================
-- DONATIONS TABLE
-- =========================================

CREATE TABLE IF NOT EXISTS donations (
    donation_id INT AUTO_INCREMENT PRIMARY KEY,
    restaurant_id VARCHAR(10),
    ngo_id INT,
    food_type VARCHAR(50) NOT NULL DEFAULT 'General',
    surplus_meals FLOAT,
    urgency_level VARCHAR(20),
    donation_status VARCHAR(30) DEFAULT 'PENDING',
    donation_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (restaurant_id)
        REFERENCES restaurants(restaurant_id),

    FOREIGN KEY (ngo_id)
        REFERENCES ngos(ngo_id)
);


-- =========================================
-- SAMPLE RESTAURANTS
-- =========================================

INSERT INTO restaurants
    (restaurant_id, restaurant_name, restaurant_type, location)
VALUES
    ('R025', 'Green Leaf Restaurant', 'Restaurant', 'Jaipur'),
    ('R026', 'Cafe Corner', 'Cafe', 'Jaipur'),
    ('R027', 'Quick Bites', 'Fast Food', 'Jaipur');


-- =========================================
-- SAMPLE NGOS
-- =========================================

INSERT INTO ngos
    (ngo_name, distance_km, capacity_meals, food_type)
VALUES
    ('Hope Foundation', 2.5, 100, 'General'),
    ('Helping Hands', 5.0, 50, 'General'),
    ('Care & Share', 3.2, 150, 'General'),
    ('Food Rescue Center', 1.8, 75, 'General');


-- =========================================
-- CHECK DATA
-- =========================================

SELECT * FROM restaurants;

SELECT * FROM ngos;

SELECT * FROM donations;