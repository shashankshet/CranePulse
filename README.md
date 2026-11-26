# CranePulse
### Monitor. Predict. Prevent.

CranePulse is a prototype equipment monitoring platform for cranes. It simulates industrial crane PLC data using an OPC UA server and visualizes real-time machine telemetry through an interactive dashboard.

The initial goal is to build a foundation for multi-brand crane monitoring, equipment health tracking, anomaly detection, and predictive maintenance.

## 1. Project Overview

CranePulse currently has two main components:

1. **Crane OPC UA Simulator** – Simulates a crane PLC by exposing machine parameters through an OPC UA server.
2. **Monitoring Dashboard** – Connects to the OPC UA server, reads telemetry, calculates a demo health score, and displays machine status, trends, and alerts.

### Architecture

```text
┌─────────────────────────┐
│   Crane PLC Simulator   │
│                         │
│  Motor Temperature      │
│  Motor Current          │
│  Gearbox Vibration      │
│  Crane Load             │
│  Brake Status           │
│  Operating Hours        │
└────────────┬────────────┘
             │
             │ OPC UA
             │ opc.tcp://localhost:4840
             ▼
┌─────────────────────────┐
│   OPC UA Server         │
│   Python OPC UA         │
└────────────┬────────────┘
             │
             │ Telemetry
             ▼
┌─────────────────────────┐
│   Streamlit Dashboard   │
│                         │
│  Live Machine Metrics   │
│  Equipment Health Score │
│  Temperature Trends     │
│  Vibration Trends       │
│  Alerts & Notifications │
└─────────────────────────┘
```

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| Industrial communication | OPC UA |
| OPC UA library | python-opcua |
| Dashboard | Streamlit |
| Data processing | Pandas, NumPy |
| Visualization | Plotly |
| Dashboard refresh | Streamlit Autorefresh |

## 3. Project Structure

```text
crane-pulse/
│
├── plc_simulator/
│   └── crane_opcua_server.py
│
├── dashboard/
│   └── app.py
│
├── requirements.txt
│
└── README.md
```

## 4. Simulated Crane Parameters

The OPC UA server exposes the following parameters for a demo crane identified as `CRN-001`.

| Parameter | Data Type | Unit |
|---|---|---|
| HoistMotorTemperature | Float | °C |
| HoistMotorCurrent | Float | A |
| HoistMotorRPM | Float | RPM |
| GearboxTemperature | Float | °C |
| GearboxVibration | Float | mm/s |
| CraneLoad | Float | Tonnes |
| OperatingHours | Float | Hours |
| BrakeCycleCount | Integer | Cycles |
| BrakeEngaged | Boolean | - |
| WindSpeed | Float | km/h |
| OverloadTrip | Boolean | - |
| EmergencyStop | Boolean | - |
| MachineStatus | String | - |
| LastUpdated | String | Timestamp |

The simulator updates machine values periodically and introduces gradual changes in selected parameters to demonstrate abnormal operating conditions.

## 5. Prerequisites

- Python 3.10–3.12 recommended
- pip
- macOS, Linux, or Windows
- A web browser

## 6. Installation

Clone the repository:

```bash
git clone <your-repository-url>
cd crane-pulse
```

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate it.

**macOS / Linux:**

```bash
source venv/bin/activate
```

**Windows:**

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 7. Running the Application

The simulator and dashboard run in separate terminals.

### Terminal 1: Start the OPC UA Crane Simulator

```bash
python plc_simulator/crane_opcua_server.py
```

The OPC UA server will start at:

```text
opc.tcp://0.0.0.0:4840/crane/server/
```

Keep this terminal running.

### Terminal 2: Start the Dashboard

Activate the same virtual environment and run:

```bash
streamlit run dashboard/app.py
```

Open the dashboard in your browser:

```text
http://localhost:8501
```

The dashboard will connect to the local OPC UA server and refresh the displayed telemetry automatically.

## 8. Dashboard Features

### Live Monitoring
- Current crane operating status
- Hoist motor temperature
- Motor current and RPM
- Gearbox temperature and vibration
- Crane load and operating hours

### Equipment Health
- Demo equipment health score
- Component-level condition indicators
- Rule-based abnormal condition detection

### Trends
- Motor temperature history
- Gearbox vibration history
- Recent telemetry samples

### Alerts
- High motor temperature
- High gearbox temperature
- Abnormal gearbox vibration
- Overload trip
- Emergency stop status

## 9. Health Score and Alert Logic

The current prototype uses simple rule-based thresholds to demonstrate equipment health monitoring.

Examples:

| Parameter | Illustrative condition |
|---|---|
| Motor temperature | Warning above 75°C |
| Motor temperature | Critical above 85°C |
| Gearbox vibration | Warning above 4.5 mm/s |
| Gearbox vibration | Critical above 7 mm/s |
| Gearbox temperature | Warning above 70°C |
| Gearbox temperature | Critical above 80°C |

These values are demonstration thresholds only. They are not certified crane operating limits or manufacturer recommendations.

Real-world thresholds must be determined using equipment specifications, sensor characteristics, operating conditions, and maintenance history.

## 10. Current Limitations

This is an early-stage prototype.

- The crane PLC is simulated, not connected to physical equipment.
- Telemetry is generated using random values and simple simulation rules.
- Historical data is stored in Streamlit session state and is not persistent.
- Health scoring is rule-based, not machine-learning-based.
- No actual remaining useful life (RUL) prediction is implemented.
- OPC UA security is not configured for this local demo.

**Safety note:** The application is intended for read-only monitoring. It must not replace PLC safety logic, emergency-stop circuits, overload protection, or certified crane control systems. Do not expose the demo OPC UA endpoint to an untrusted network.

## 11. Development Roadmap

| Phase | Planned functionality |
|---|---|
| Phase 1 | OPC UA crane simulator and live dashboard |
| Phase 2 | FastAPI-based telemetry ingestion service |
| Phase 3 | PostgreSQL / TimescaleDB historical storage |
| Phase 4 | Equipment health monitoring and anomaly detection |
| Phase 5 | Predictive maintenance and failure-risk analysis |
| Phase 6 | Maintenance recommendations and downtime analytics |
| Phase 7 | Multi-crane and multi-customer fleet monitoring |
| Phase 8 | Integration with real PLCs and industrial equipment |

## 12. Long-Term Vision

CranePulse aims to become a multi-brand equipment intelligence platform that helps crane owners, fleet operators, and maintenance teams:

- Monitor equipment health remotely.
- Detect abnormal operating conditions early.
- Reduce unplanned downtime.
- Improve maintenance planning.
- Understand equipment utilization.
- Make data-driven maintenance decisions.

The longer-term vision is to move from basic monitoring to predictive maintenance and fleet-wide equipment intelligence.

---

**CranePulse — Monitor. Predict. Prevent.**