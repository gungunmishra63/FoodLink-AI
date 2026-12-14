import { useState, useEffect } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [page, setPage] = useState("predict");

  const [form, setForm] = useState({
    restaurant_id: "R025",
    day_of_week: "Saturday",
    is_weekend: 1,
    orders: 180,
    meals_prepared: 220,
    previous_surplus: 25,
    restaurant_type: "Restaurant",
    food_type: "Veg",
    event_day: 0,
    temperature: 30,
  });

  const [result, setResult] = useState(null);
  const [donations, setDonations] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [loadingAnalytics, setLoadingAnalytics] = useState(false);
  const [loading, setLoading] = useState(false);
  const [loadingDonations, setLoadingDonations] = useState(false);
  const [error, setError] = useState("");

  // ==================================================
  // FORM CHANGE
  // ==================================================

  const handleChange = (e) => {
    const { name, value } = e.target;

    let newValue = value;

    if (
      name === "orders" ||
      name === "meals_prepared" ||
      name === "previous_surplus" ||
      name === "temperature"
    ) {
      newValue = Number(value);
    }

    if (
      name === "is_weekend" ||
      name === "event_day"
    ) {
      newValue = Number(value);
    }

    setForm({
      ...form,
      [name]: newValue,
    });
  };


  // ==================================================
  // PREDICT SURPLUS + MATCH NGO
  // ==================================================

  const predictSurplus = async () => {
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(
        `${API_URL}/match-ngo`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(form),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Prediction failed"
        );
      }

      setResult(data);

    } catch (err) {
      setError(err.message);

    } finally {
      setLoading(false);
    }
  };


  // ==================================================
  // GET DONATIONS
  // ==================================================

  const fetchDonations = async () => {
    setLoadingDonations(true);
    setError("");

    try {
      const response = await fetch(
        `${API_URL}/donations`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to load donations"
        );
      }

      setDonations(data.donations || []);

    } catch (err) {
      setError(err.message);

    } finally {
      setLoadingDonations(false);
    }
  };


  // ==================================================
  // GET ANALYTICS
  // ==================================================

  const fetchAnalytics = async () => {
    setLoadingAnalytics(true);

    try {
      const response = await fetch(`${API_URL}/analytics/summary`);
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to load analytics");
      }

      setAnalytics(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoadingAnalytics(false);
    }
  };


  // ==================================================
  // LOAD DONATIONS WHEN DASHBOARD OPENS
  // ==================================================

  useEffect(() => {
    if (page === "dashboard") {
      fetchDonations();
      fetchAnalytics();
    }
  }, [page]);


  // ==================================================
  // UPDATE DONATION STATUS
  // ==================================================

  const updateStatus = async (
    donationId,
    status
  ) => {
    try {
      const response = await fetch(
        `${API_URL}/donations/${donationId}/status`,
        {
          method: "PATCH",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            status: status,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to update status"
        );
      }

      // Refresh table
      fetchDonations();

    } catch (err) {
      setError(err.message);
    }
  };


  // ==================================================
  // STATISTICS
  // ==================================================

  const totalDonations = donations.length;

  const pendingDonations = donations.filter(
    (d) => d.donation_status === "PENDING"
  ).length;

  const acceptedDonations = donations.filter(
    (d) => d.donation_status === "ACCEPTED"
  ).length;

  const completedDonations = donations.filter(
    (d) => d.donation_status === "COMPLETED"
  ).length;


  // ==================================================
  // STATUS BUTTONS
  // ==================================================

  const renderStatusButtons = (donation) => {

    const currentStatus =
      donation.donation_status;

    if (currentStatus === "PENDING") {
      return (
        <button
          className="small-btn accepted-btn"
          onClick={() =>
            updateStatus(
              donation.donation_id,
              "ACCEPTED"
            )
          }
        >
          Accept
        </button>
      );
    }

    if (currentStatus === "ACCEPTED") {
      return (
        <button
          className="small-btn pickup-btn"
          onClick={() =>
            updateStatus(
              donation.donation_id,
              "PICKED_UP"
            )
          }
        >
          Picked Up
        </button>
      );
    }

    if (currentStatus === "PICKED_UP") {
      return (
        <button
          className="small-btn complete-btn"
          onClick={() =>
            updateStatus(
              donation.donation_id,
              "COMPLETED"
            )
          }
        >
          Complete
        </button>
      );
    }

    return (
      <span className="finished-text">
        ✓ Finished
      </span>
    );
  };


  // ==================================================
  // MAIN UI
  // ==================================================

  return (
    <div className="app">

      {/* ============================================
          NAVBAR
      ============================================ */}

      <nav className="navbar">

        <div
          className="logo"
          onClick={() => setPage("predict")}
        >
          🌱 FoodLink <span>AI</span>
        </div>

        <div className="nav-links">

          <button
            className={
              page === "predict"
                ? "nav-btn active"
                : "nav-btn"
            }
            onClick={() => setPage("predict")}
          >
            🤖 Predict
          </button>

          <button
            className={
              page === "dashboard"
                ? "nav-btn active"
                : "nav-btn"
            }
            onClick={() => setPage("dashboard")}
          >
            📊 Dashboard
          </button>

        </div>

        <div className="tagline">
          Predict. Connect. Rescue.
        </div>

      </nav>


      {/* ============================================
          PREDICTION PAGE
      ============================================ */}

      {page === "predict" && (

        <>

          <section className="hero">

            <div className="hero-content">

              <div className="badge">
                🤖 AI Powered Food Rescue
              </div>

              <h1>
                Turn Food Surplus
                <br />
                Into <span>Social Impact</span>
              </h1>

              <p>
                FoodLink AI predicts restaurant food
                surplus and intelligently connects
                excess food with suitable NGOs.
              </p>

            </div>

          </section>


          <main className="container">

            {/* FORM */}

            <section className="card">

              <div className="card-header">

                <h2>
                  🍽️ Restaurant Information
                </h2>

                <p>
                  Enter restaurant details to predict
                  food surplus and find an NGO.
                </p>

              </div>


              <div className="form-grid">

                <div className="form-group">
                  <label>
                    Restaurant ID
                  </label>

                  <input
                    type="text"
                    name="restaurant_id"
                    value={form.restaurant_id}
                    onChange={handleChange}
                  />
                </div>


                <div className="form-group">
                  <label>
                    Day of Week
                  </label>

                  <select
                    name="day_of_week"
                    value={form.day_of_week}
                    onChange={handleChange}
                  >
                    <option>Monday</option>
                    <option>Tuesday</option>
                    <option>Wednesday</option>
                    <option>Thursday</option>
                    <option>Friday</option>
                    <option>Saturday</option>
                    <option>Sunday</option>
                  </select>
                </div>


                <div className="form-group">
                  <label>
                    Restaurant Type
                  </label>

                  <select
                    name="restaurant_type"
                    value={form.restaurant_type}
                    onChange={handleChange}
                  >
                    <option>Restaurant</option>
                    <option>Cafe</option>
                    <option>Fast Food</option>
                  </select>
                </div>


                <div className="form-group">
                  <label>
                    Food Type
                  </label>

                  <select
                    name="food_type"
                    value={form.food_type}
                    onChange={handleChange}
                  >
                    <option value="Veg">Veg</option>
                    <option value="Non-Veg">Non-Veg</option>
                    <option value="Dairy">Dairy</option>
                    <option value="Bakery">Bakery</option>
                    <option value="General">General</option>
                  </select>
                </div>


                <div className="form-group">
                  <label>
                    Orders
                  </label>

                  <input
                    type="number"
                    name="orders"
                    value={form.orders}
                    onChange={handleChange}
                  />
                </div>


                <div className="form-group">
                  <label>
                    Meals Prepared
                  </label>

                  <input
                    type="number"
                    name="meals_prepared"
                    value={form.meals_prepared}
                    onChange={handleChange}
                  />
                </div>


                <div className="form-group">
                  <label>
                    Previous Surplus
                  </label>

                  <input
                    type="number"
                    name="previous_surplus"
                    value={form.previous_surplus}
                    onChange={handleChange}
                  />
                </div>


                <div className="form-group">
                  <label>
                    Event Day
                  </label>

                  <select
                    name="event_day"
                    value={form.event_day}
                    onChange={handleChange}
                  >
                    <option value={0}>
                      No
                    </option>

                    <option value={1}>
                      Yes
                    </option>
                  </select>
                </div>


                <div className="form-group">
                  <label>
                    Temperature (°C)
                  </label>

                  <input
                    type="number"
                    name="temperature"
                    value={form.temperature}
                    onChange={handleChange}
                  />
                </div>

              </div>


              <button
                className="predict-btn"
                onClick={predictSurplus}
                disabled={loading}
              >
                {loading
                  ? "🤖 Predicting..."
                  : "🤖 Predict Surplus & Find NGO"}
              </button>


              {error && (
                <div className="error">
                  ❌ {error}
                </div>
              )}

            </section>


            {/* RESULTS */}

            {result && (

              <section className="results">

                <div className="result-card">

                  <div className="result-icon">
                    🍱
                  </div>

                  <div>

                    <p className="result-label">
                      Predicted Food Surplus
                    </p>

                    <h2>
                      {result.predicted_surplus}
                      <span> meals</span>
                    </h2>

                    <div
                      className={`level ${result.surplus_level.toLowerCase()}`}
                    >
                      {result.surplus_level}
                    </div>

                  </div>

                </div>


                {result.best_ngo ? (

                  <div className="result-card">

                    <div className="result-icon">
                      🤝
                    </div>

                    <div className="ngo-info">

                      <p className="result-label">
                        Recommended NGO
                      </p>

                      <h2>
                        {result.best_ngo}
                      </h2>

                      <div className="ngo-details">

                        <span>
                          📍 {result.distance_km} km
                        </span>

                        <span>
                          🍱 Capacity:{" "}
                          {result.ngo_capacity}
                        </span>

                        <span>
                          ⭐ Score:{" "}
                          {result.matching_score}
                        </span>

                      </div>

                      <div className="status">
                        🟡 Donation{" "}
                        {result.donation_status}
                      </div>

                      <p className="success-message">
                        Donation created successfully!
                        ID: #{result.donation_id}
                      </p>

                    </div>

                  </div>

                ) : (

                  <div className="result-card">

                    <div>
                      <h2>
                        😔 No Suitable NGO Found
                      </h2>

                      <p>
                        No NGO currently has enough
                        capacity to handle this surplus.
                      </p>
                    </div>

                  </div>

                )}

              </section>

            )}

          </main>

        </>

      )}


      {/* ============================================
          DASHBOARD PAGE
      ============================================ */}

      {page === "dashboard" && (

        <main className="dashboard-container">

          <div className="dashboard-heading">

            <div>
              <div className="badge dashboard-badge">
                📊 Food Rescue Analytics
              </div>

              <h1>
                Donation Dashboard
              </h1>

              <p>
                Track food donations and NGO
                collection status.
              </p>
            </div>

            <button
              className="refresh-btn"
              onClick={() => {
                fetchDonations();
                fetchAnalytics();
              }}
            >
              🔄 Refresh
            </button>

          </div>


          {error && (
            <div className="error">
              ❌ {error}
            </div>
          )}


          {/* STATISTICS */}

          <div className="stats-grid">

            <div className="stat-card">

              <div className="stat-icon">
                📦
              </div>

              <div>
                <p>
                  Total Donations
                </p>

                <h2>
                  {totalDonations}
                </h2>
              </div>

            </div>


            <div className="stat-card">

              <div className="stat-icon">
                🟡
              </div>

              <div>
                <p>
                  Pending
                </p>

                <h2>
                  {pendingDonations}
                </h2>
              </div>

            </div>


            <div className="stat-card">

              <div className="stat-icon">
                🔵
              </div>

              <div>
                <p>
                  Accepted
                </p>

                <h2>
                  {acceptedDonations}
                </h2>
              </div>

            </div>


            <div className="stat-card">

              <div className="stat-icon">
                🟢
              </div>

              <div>
                <p>
                  Completed
                </p>

                <h2>
                  {completedDonations}
                </h2>
              </div>

            </div>

          </div>


          {/* ANALYTICS OVERVIEW */}

          {loadingAnalytics ? (
            <div className="loading">Loading analytics...</div>
          ) : analytics ? (
            <>
              <section className="stats-grid analytics-stats">
                <div className="stat-card">
                  <div className="stat-icon">🍱</div>
                  <div><p>Total Surplus Meals</p><h2>{Number(analytics.totals.total_surplus_meals).toLocaleString()}</h2></div>
                </div>
                <div className="stat-card">
                  <div className="stat-icon">🌱</div>
                  <div><p>Meals Rescued</p><h2>{Number(analytics.totals.meals_rescued).toLocaleString()}</h2></div>
                </div>
                <div className="stat-card">
                  <div className="stat-icon">📈</div>
                  <div><p>Rescue Rate</p><h2>{Number(analytics.totals.total_surplus_meals) > 0 ? ((Number(analytics.totals.meals_rescued) / Number(analytics.totals.total_surplus_meals)) * 100).toFixed(1) : "0.0"}%</h2></div>
                </div>
                <div className="stat-card">
                  <div className="stat-icon">🤝</div>
                  <div><p>Total Donations</p><h2>{analytics.totals.total_donations}</h2></div>
                </div>
              </section>

              <div className="analytics-grid">
                <section className="analytics-card">
                  <h2>📅 Monthly Donation Trend</h2>
                  <p className="analytics-subtitle">Donation records over the last six months</p>
                  {analytics.monthly_trend.length ? (
                    <div className="bar-chart">
                      {analytics.monthly_trend.map((item) => {
                        const maxCount = Math.max(...analytics.monthly_trend.map((entry) => Number(entry.donation_count)), 1);
                        return (
                          <div className="bar-item" key={item.month}>
                            <strong>{item.donation_count}</strong>
                            <div className="bar-track"><div className="bar-fill" style={{ height: `${(Number(item.donation_count) / maxCount) * 100}%` }} /></div>
                            <span>{item.month}</span>
                          </div>
                        );
                      })}
                    </div>
                  ) : <p className="analytics-empty">No monthly donation data yet.</p>}
                </section>

                <section className="analytics-card">
                  <h2>📦 Donation Status</h2>
                  <p className="analytics-subtitle">Current status of all donations</p>
                  {analytics.status_breakdown.length ? analytics.status_breakdown.map((item) => {
                    const percentage = Number(analytics.totals.total_donations) ? (Number(item.donation_count) / Number(analytics.totals.total_donations)) * 100 : 0;
                    return (
                      <div className="breakdown-row" key={item.status}>
                        <div className="breakdown-label"><span>{item.status.replace("_", " ")}</span><strong>{item.donation_count}</strong></div>
                        <div className="progress-track"><div className="progress-fill" style={{ width: `${percentage}%` }} /></div>
                      </div>
                    );
                  }) : <p className="analytics-empty">No donation status data yet.</p>}
                </section>

                <section className="analytics-card">
                  <h2>🥗 Food Type Breakdown</h2>
                  <p className="analytics-subtitle">Donations by food category</p>
                  {analytics.food_type_breakdown.length ? analytics.food_type_breakdown.map((item) => (
                    <div className="simple-list-row" key={item.food_type}>
                      <span>{item.food_type}</span>
                      <strong>{item.donation_count} donations · {Number(item.surplus_meals).toLocaleString()} meals</strong>
                    </div>
                  )) : <p className="analytics-empty">No food category data yet.</p>}
                </section>

                <section className="analytics-card">
                  <h2>🏆 Top NGOs</h2>
                  <p className="analytics-subtitle">Ranked by donation count</p>
                  {analytics.top_ngos.length ? analytics.top_ngos.map((item, index) => (
                    <div className="simple-list-row" key={item.ngo_name}>
                      <span>{index + 1}. {item.ngo_name}</span>
                      <strong>{item.donation_count} donations · {Number(item.meals_rescued).toLocaleString()} rescued meals</strong>
                    </div>
                  )) : <p className="analytics-empty">No NGO data yet.</p>}
                </section>
              </div>
            </>
          ) : (
            <div className="analytics-empty">Analytics are not available. Check that the backend API is running.</div>
          )}

          {/* DONATION TABLE */}

          <section className="table-card">

            <div className="table-header">

              <div>
                <h2>
                  🤝 Recent Donations
                </h2>

                <p>
                  Restaurant food rescue requests
                </p>
              </div>

              <span className="count-badge">
                {totalDonations} Records
              </span>

            </div>


            {loadingDonations ? (

              <div className="loading">
                🔄 Loading donations...
              </div>

            ) : donations.length === 0 ? (

              <div className="empty-state">

                <div>
                  📭
                </div>

                <h3>
                  No donations yet
                </h3>

                <p>
                  Create a donation from the
                  prediction page.
                </p>

                <button
                  className="predict-small-btn"
                  onClick={() => setPage("predict")}
                >
                  🤖 Make Prediction
                </button>

              </div>

            ) : (

              <div className="table-wrapper">

                <table>

                  <thead>

                    <tr>
                      <th>ID</th>
                      <th>Restaurant</th>
                      <th>NGO</th>
                      <th>Food Type</th>
                      <th>Surplus</th>
                      <th>Urgency</th>
                      <th>Status</th>
                      <th>Action</th>
                    </tr>

                  </thead>

                  <tbody>

                    {donations.map(
                      (donation) => (

                        <tr
                          key={
                            donation.donation_id
                          }
                        >

                          <td>
                            <strong>
                              #
                              {
                                donation.donation_id
                              }
                            </strong>
                          </td>

                          <td>
                            <strong>
                              {
                                donation.restaurant_name ||
                                donation.restaurant_id
                              }
                            </strong>

                            <small>
                              {
                                donation.restaurant_id
                              }
                            </small>
                          </td>

                          <td>
                            {
                              donation.ngo_name
                            }
                          </td>

                          <td>
                            {
                              donation.food_type || "—"
                            }
                          </td>

                          <td>
                            🍱{" "}
                            {
                              donation.surplus_meals
                            }
                          </td>

                          <td>

                            <span
                              className={`urgency ${donation.urgency_level.toLowerCase()}`}
                            >
                              {
                                donation.urgency_level
                              }
                            </span>

                          </td>

                          <td>

                            <span
                              className={`donation-status ${donation.donation_status.toLowerCase()}`}
                            >
                              {
                                donation.donation_status
                              }
                            </span>

                          </td>

                          <td>
                            {renderStatusButtons(
                              donation
                            )}
                          </td>

                        </tr>

                      )
                    )}

                  </tbody>

                </table>

              </div>

            )}

          </section>

        </main>

      )}


      {/* ============================================
          FOOTER
      ============================================ */}

      <footer>

        <p>
          🌱 <strong>FoodLink AI</strong>
        </p>

        <span>
          Predict. Connect. Rescue.
        </span>

      </footer>

    </div>
  );
}

export default App;