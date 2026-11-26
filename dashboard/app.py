
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from datetime import datetime
from opcua import Client, ua
from streamlit_autorefresh import st_autorefresh


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

OPC_ENDPOINT = "opc.tcp://127.0.0.1:4840/crane/server/"

NAMESPACE_URI = "urn:cranepulse:crane:demo"

st.set_page_config(
    page_title="CranePulse",
    page_icon="🏗️",
    layout="wide"
)


# --------------------------------------------------
# PAGE STYLING
# --------------------------------------------------

st.markdown("""
<style>
.metric-card {
    background: #17212f;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #344256;
}
.metric-label {
    color: #aab8c8;
    font-size: 14px;
}
.metric-value {
    font-size: 29px;
    font-weight: 700;
    color: white;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# OPC UA CLIENT
# --------------------------------------------------

TAG_NAMES = [
    "HoistMotorTemperature",
    "HoistMotorCurrent",
    "HoistMotorRPM",
    "GearboxTemperature",
    "GearboxVibration",
    "CraneLoad",
    "OperatingHours",
    "BrakeCycleCount",
    "BrakeEngaged",
    "WindSpeed",
    "OverloadTrip",
    "EmergencyStop",
    "MachineStatus",
    "LastUpdated",
]


def read_plc_data():

    client = Client(OPC_ENDPOINT, timeout=3)

    try:
        client.connect()

        namespace_index = client.get_namespace_index(
            NAMESPACE_URI
        )

        result = {}

        for tag in TAG_NAMES:

            node = client.get_node(
                ua.NodeId(tag, namespace_index)
            )

            result[tag] = node.get_value()

        result["connection_status"] = "Connected"

        return result

    except Exception as e:

        return {
            "connection_status": "Disconnected",
            "error": str(e)
        }

    finally:
        try:
            client.disconnect()
        except Exception:
            pass


# --------------------------------------------------
# HEALTH SCORE
# --------------------------------------------------

def calculate_health(data):

    score = 100

    temp = data["HoistMotorTemperature"]
    vibration = data["GearboxVibration"]
    gearbox_temp = data["GearboxTemperature"]

    # Illustrative demo thresholds only.
    if temp > 85:
        score -= 25
    elif temp > 75:
        score -= 10

    if vibration > 7:
        score -= 30
    elif vibration > 4.5:
        score -= 15

    if gearbox_temp > 80:
        score -= 20
    elif gearbox_temp > 70:
        score -= 10

    if data["OverloadTrip"]:
        score -= 20

    if data["EmergencyStop"]:
        score -= 10

    return max(0, min(score, 100))


# --------------------------------------------------
# ALERT ENGINE
# --------------------------------------------------

def generate_alerts(data):

    alerts = []

    if data["HoistMotorTemperature"] > 85:
        alerts.append(
            ("CRITICAL", "Hoist motor temperature is high")
        )

    elif data["HoistMotorTemperature"] > 75:
        alerts.append(
            ("WARNING", "Hoist motor temperature elevated")
        )

    if data["GearboxVibration"] > 7:
        alerts.append(
            ("CRITICAL", "Gearbox vibration is high")
        )

    elif data["GearboxVibration"] > 4.5:
        alerts.append(
            ("WARNING", "Gearbox vibration increasing")
        )

    if data["GearboxTemperature"] > 80:
        alerts.append(
            ("CRITICAL", "Gearbox temperature is high")
        )

    if data["OverloadTrip"]:
        alerts.append(
            ("CRITICAL", "Crane overload signal active")
        )

    if data["EmergencyStop"]:
        alerts.append(
            ("CRITICAL", "Emergency stop signal active")
        )

    return alerts


# --------------------------------------------------
# HISTORY STORAGE
# --------------------------------------------------

if "history" not in st.session_state:
    st.session_state.history = []

st_autorefresh(
    interval=2000,
    key="crane_refresh"
)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("🏗️ CranePulse")

st.caption(
    "Industrial Crane Health Monitoring & "
    "Predictive Maintenance Platform"
)

col1, col2 = st.columns([3, 1])

with col1:
    st.markdown("### CRN-001 | Main Gantry Crane")

with col2:
    st.caption("Data source: OPC UA Mock PLC")


# --------------------------------------------------
# READ DATA
# --------------------------------------------------

data = read_plc_data()

if data["connection_status"] != "Connected":

    st.error(
        "Cannot connect to OPC UA server. "
        "Please start the crane simulator first."
    )

    st.code(data.get("error", "Connection failed"))

    st.stop()


st.success("OPC UA connection established")

timestamp = datetime.now()

data["received_at"] = timestamp

st.session_state.history.append(data)

# Keep last 300 samples
st.session_state.history = (
    st.session_state.history[-300:]
)


# --------------------------------------------------
# CURRENT EQUIPMENT METRICS
# --------------------------------------------------

health = calculate_health(data)

temp = data["HoistMotorTemperature"]
vibration = data["GearboxVibration"]
load = data["CraneLoad"]

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Equipment Health",
    f"{health}/100"
)

c2.metric(
    "Motor Temperature",
    f"{temp:.1f} °C"
)

c3.metric(
    "Gearbox Vibration",
    f"{vibration:.2f} mm/s"
)

c4.metric(
    "Crane Load",
    f"{load:.2f} tonnes"
)


# --------------------------------------------------
# OPERATIONAL METRICS
# --------------------------------------------------

st.markdown("### Operational Parameters")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Motor Current",
    f"{data['HoistMotorCurrent']:.1f} A"
)

c2.metric(
    "Motor RPM",
    f"{data['HoistMotorRPM']:.0f}"
)

c3.metric(
    "Operating Hours",
    f"{data['OperatingHours']:.2f} h"
)

c4.metric(
    "Brake Cycles",
    f"{data['BrakeCycleCount']:,}"
)


# --------------------------------------------------
# COMPONENT HEALTH
# --------------------------------------------------

st.markdown("### Component Health")

component_scores = {
    "Hoist Motor": max(
        0, 100 - max(0, temp - 70) * 2
    ),

    "Gearbox": max(
        0, 100 - max(0, vibration - 2) * 12
    ),

    "Gearbox Thermal": max(
        0, 100 - max(
            0, data["GearboxTemperature"] - 55
        ) * 2
    ),
}

cols = st.columns(3)

for col, (name, score) in zip(
    cols, component_scores.items()
):

    with col:

        st.write(name)

        st.progress(
            int(max(0, min(score, 100)))
        )

        st.write(f"{score:.0f}/100")


# --------------------------------------------------
# TREND CHARTS
# --------------------------------------------------

history_df = pd.DataFrame(
    st.session_state.history
)

st.markdown("### Equipment Performance Trends")

chart1, chart2 = st.columns(2)

with chart1:

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=history_df["received_at"],
            y=history_df["HoistMotorTemperature"],
            name="Motor Temperature",
            mode="lines"
        )
    )

    fig.add_hline(
        y=75,
        line_dash="dash",
        annotation_text="Demo warning threshold"
    )

    fig.update_layout(
        title="Hoist Motor Temperature",
        yaxis_title="Temperature (°C)",
        height=350
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


with chart2:

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=history_df["received_at"],
            y=history_df["GearboxVibration"],
            name="Gearbox Vibration",
            mode="lines"
        )
    )

    fig.add_hline(
        y=4.5,
        line_dash="dash",
        annotation_text="Demo warning threshold"
    )

    fig.update_layout(
        title="Gearbox Vibration",
        yaxis_title="Vibration (mm/s)",
        height=350
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# --------------------------------------------------
# PREDICTIVE MAINTENANCE ALERTS
# --------------------------------------------------

st.markdown("### Maintenance Intelligence")

alerts = generate_alerts(data)

if alerts:

    for severity, message in alerts:

        if severity == "CRITICAL":
            st.error(f"🔴 {message}")

        else:
            st.warning(f"🟡 {message}")

else:

    st.success(
        "No abnormal conditions detected "
        "by the demo rule engine."
    )


# --------------------------------------------------
# RAW PLC DATA
# --------------------------------------------------

with st.expander("View Raw PLC Data"):

    st.json({
        key: value
        for key, value in data.items()
        if key != "received_at"
    })

with st.expander("View Historical Samples"):

    st.dataframe(
        history_df.tail(50),
        use_container_width=True
    )


st.caption(
    f"Last dashboard update: "
    f"{timestamp.strftime('%H:%M:%S')} | "
    "CranePulse Demo"
)
