import streamlit as st
import pandas as pd

st.set_page_config(page_title="Portfolio Decision Dashboard", layout="wide")

st.title("Circular Economy Portfolio Decision Dashboard")

# -----------------------------
# Helper: compute scenario
# -----------------------------
def compute_scenario(s):
    feedstock_cost = s["feedstock_cost"]
    transport_cost = s["distance"] * s["transport_rate"]

    processing_base = (
        s["energy"] + s["labor"] + s["maintenance"] + s["overhead"]
    )
    processing_cost = processing_base / (s["yield"] / 100)

    total_cost = feedstock_cost + transport_cost + processing_cost
    revenue = s["price"]

    margin = revenue - total_cost
    margin_pct = (margin / revenue) * 100

    if margin_pct > 60:
        decision = "SCALE"
    elif margin_pct > 30:
        decision = "CONDITIONAL"
    else:
        decision = "HOLD"

    return {
        "total_cost": total_cost,
        "revenue": revenue,
        "margin": margin,
        "margin_pct": margin_pct,
        "decision": decision,
        "processing_cost": processing_cost,
        "transport_cost": transport_cost,
    }

# -----------------------------
# Sidebar: scenario builder
# -----------------------------
st.sidebar.header("Create Scenario")

name = st.sidebar.text_input("Scenario Name", "New Scenario")
price = st.sidebar.slider("Selling Price ($/ton)", 500, 1500, 1100)
feedstock_cost = st.sidebar.slider("Feedstock Cost ($/ton)", 0, 200, 25)
distance = st.sidebar.slider("Transport Distance (miles)", 0, 200, 35)
transport_rate = st.sidebar.slider("Transport Cost ($/mile)", 0.1, 2.0, 0.5)

yield_rate = st.sidebar.slider("Yield (%)", 50, 100, 85)
energy = st.sidebar.slider("Energy Cost", 0, 300, 120)
labor = st.sidebar.slider("Labor Cost", 0, 200, 80)
maintenance = st.sidebar.slider("Maintenance Cost", 0, 100, 20)
overhead = st.sidebar.slider("Overhead Cost", 0, 100, 30)

if "portfolio" not in st.session_state:
    st.session_state.portfolio = []

# Add scenario
if st.sidebar.button("Add Scenario"):
    scenario = {
        "name": name,
        "price": price,
        "feedstock_cost": feedstock_cost,
        "distance": distance,
        "transport_rate": transport_rate,
        "yield": yield_rate,
        "energy": energy,
        "labor": labor,
        "maintenance": maintenance,
        "overhead": overhead,
    }
    result = compute_scenario(scenario)
    st.session_state.portfolio.append({**scenario, **result})

# -----------------------------
# Portfolio Table
# -----------------------------
st.subheader("Portfolio Overview")

if len(st.session_state.portfolio) == 0:
    st.warning("No scenarios yet. Add one from the sidebar.")
else:
    df = pd.DataFrame(st.session_state.portfolio)

    # Ranking
    df = df.sort_values(by="margin_pct", ascending=False)

    st.dataframe(
        df[["name", "margin_pct", "margin", "total_cost", "decision"]],
        use_container_width=True
    )

    # -----------------------------
    # Top Recommendation
    # -----------------------------
    best = df.iloc[0]

    st.subheader("Top Recommendation")
    st.metric("Best Scenario", best["name"])
    st.metric("Decision", best["decision"])
    st.metric("Margin %", f"{best['margin_pct']:.1f}%")

    # -----------------------------
    # Drill Down
    # -----------------------------
    st.subheader("Drill Down Analysis")

    selected = st.selectbox("Select Scenario", df["name"])
    row = df[df["name"] == selected].iloc[0]

    col1, col2, col3 = st.columns(3)
    col1.metric("Revenue", f"${row['revenue']}")
    col2.metric("Total Cost", f"${row['total_cost']:.2f}")
    col3.metric("Margin", f"${row['margin']:.2f}")

    st.write("### Cost Breakdown")
    st.write({
        "Feedstock": row["feedstock_cost"],
        "Transport": row["transport_cost"],
        "Processing": round(row["processing_cost"], 2),
    })

    # -----------------------------
    # Executive Brief
    # -----------------------------
    st.subheader("Executive Brief")

    brief = f"""
    Scenario **{row['name']}** yields a **{row['margin_pct']:.1f}% margin**.
    
    Primary cost driver: processing (${row['processing_cost']:.2f}/ton).
    
    Transport impact: ${row['transport_cost']:.2f}/ton over {row['distance']} miles.
    
    Recommendation: **{row['decision']}**.
    """

    st.info(brief)

    # -----------------------------
    # Sensitivity Insight
    # -----------------------------
    st.subheader("Sensitivity Insight")

    if row["margin_pct"] < 30:
        st.warning("Scenario is highly sensitive to cost increases.")
    elif row["margin_pct"] < 60:
        st.info("Moderate sensitivity. Optimization recommended.")
    else:
        st.success("Robust margins. Suitable for scaling.")

# -----------------------------
# Reset Button
# -----------------------------
if st.button("Reset Portfolio"):
    st.session_state.portfolio = []
