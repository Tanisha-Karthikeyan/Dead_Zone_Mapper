import streamlit as st
from streamlit_autorefresh import st_autorefresh
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
import subprocess
import re
from datetime import datetime

# =====================================
# PAGE CONFIG
# =====================================

st.set_page_config(
    page_title="Dead Zone Mapper",
    layout="wide"
)

# =====================================
# AUTO REFRESH
# =====================================

st_autorefresh(interval=5000, key="refresh")

# =====================================
# CUSTOM CSS
# =====================================

st.markdown("""
<style>

.main {
    background-color: #0B1120;
}

.block-container {
    padding-top: 1rem;
    padding-bottom: 1rem;
}

.metric-card {
    background-color: #111827;
    padding: 18px;
    border-radius: 15px;
    border: 1px solid #1F2937;
    margin-bottom: 10px;
}

.metric-title {
    font-size: 15px;
    color: #94A3B8;
    margin-bottom: 8px;
}

.metric-value {
    font-size: 28px;
    font-weight: bold;
    color: white;
}

.status-strong {
    color: #4CC9F0;
    font-weight: bold;
    font-size: 20px;
}

.status-medium {
    color: #4895EF;
    font-weight: bold;
    font-size: 20px;
}

.status-weak {
    color: #4361EE;
    font-weight: bold;
    font-size: 20px;
}

.small-text {
    color: #94A3B8;
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)

# =====================================
# TITLE
# =====================================

st.title("AI-Based Wi-Fi Dead Zone Detection System")

st.caption(
    "Live Wi-Fi Monitoring, Dead Zone Detection and Connectivity Analysis"
)

# =====================================
# LOAD DATA
# =====================================

data = pd.read_csv("network_data.csv")

# =====================================
# GRID MAP
# =====================================

grid_map = {
    "G1": (0, 0),
    "G2": (1, 0),
    "G3": (2, 0),
    "G4": (0, 1),
    "G5": (1, 1),
    "G6": (2, 1),
    "G7": (3, 1)
}

# =====================================
# ADD COORDINATES
# =====================================

data["X"] = data["Location"].map(lambda x: grid_map[x][0])
data["Y"] = data["Location"].map(lambda x: grid_map[x][1])

# =====================================
# SIGNAL CLASSIFICATION
# =====================================

def classify_signal(rssi):

    if rssi > -60:
        return "Strong"

    elif rssi > -67:
        return "Medium"

    else:
        return "Weak"

data["Signal_Label"] = data["RSSI(dBm)"].apply(classify_signal)

# =====================================
# AVERAGE DATA
# =====================================

avg_location_data = data.groupby("Location")["RSSI(dBm)"].mean()

# =====================================
# LIVE RSSI FUNCTION
# =====================================

def get_live_rssi():

    output = subprocess.check_output(
        "netsh wlan show interfaces",
        shell=True
    ).decode()

    match = re.search(r"Rssi\s+:\s+(-\d+)", output)

    if match:
        return int(match.group(1))

    return None

# =====================================
# GET LIVE RSSI
# =====================================

live_rssi = get_live_rssi()

# =====================================
# SESSION STATE
# =====================================

if "rssi_history" not in st.session_state:
    st.session_state.rssi_history = []

if live_rssi is not None:

    st.session_state.rssi_history.append(live_rssi)

    st.session_state.rssi_history = (
        st.session_state.rssi_history[-20:]
    )

# =====================================
# LOCATION DETECTION
# =====================================

if live_rssi is not None:

    closest_zone = min(
        avg_location_data.index,
        key=lambda zone: abs(avg_location_data[zone] - live_rssi)
    )

else:
    closest_zone = "Unknown"

# =====================================
# SIGNAL STATUS
# =====================================

if live_rssi is not None:

    if live_rssi > -60:
        signal_status = "Strong"
        status_class = "status-strong"

    elif live_rssi > -67:
        signal_status = "Medium"
        status_class = "status-medium"

    else:
        signal_status = "Weak"
        status_class = "status-weak"

else:
    signal_status = "Unavailable"
    status_class = "status-weak"

# =====================================
# SIGNAL PERCENTAGE
# =====================================

if live_rssi is not None:
    signal_percent = max(0, min(100, 2 * (live_rssi + 100)))
else:
    signal_percent = 0

# =====================================
# TIMESTAMP
# =====================================

current_time = datetime.now().strftime(
    "%d-%m-%Y %I:%M:%S %p"
)

# =====================================
# TOP METRICS
# =====================================

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Estimated Zone</div>
        <div class="metric-value">{closest_zone}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:

    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Live RSSI</div>
        <div class="metric-value">{live_rssi} dBm</div>
    </div>
    """, unsafe_allow_html=True)

with col3:

    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Signal Status</div>
        <div class="{status_class}">{signal_status}</div>
    </div>
    """, unsafe_allow_html=True)

with col4:

    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">Last Updated</div>
        <div class="small-text">{current_time}</div>
    </div>
    """, unsafe_allow_html=True)

# =====================================
# SIGNAL BAR
# =====================================

st.subheader("Live Signal Strength")

st.progress(signal_percent)

st.write(f"Signal Strength: {signal_percent}%")

# =====================================
# PREDICTIVE WARNING
# =====================================

if len(st.session_state.rssi_history) >= 3:

    last_three = st.session_state.rssi_history[-3:]

    if (
        last_three[0] > last_three[1]
        and last_three[1] > last_three[2]
    ):

        st.markdown("""
        <div style="
            background-color:#172554;
            padding:15px;
            border-radius:12px;
            color:#93C5FD;
            margin-bottom:15px;
        ">
            Network quality is degrading continuously.
        </div>
        """, unsafe_allow_html=True)

# =====================================
# MAIN DASHBOARD
# =====================================

left_col, right_col = st.columns([1, 1])

# =====================================
# LEFT PANEL
# =====================================

with left_col:

    st.subheader("Connectivity Insights")

    best_zone = avg_location_data.idxmax()

    weak_zone = avg_location_data.idxmin()

    st.markdown(f"""
    <div style="
        background-color:#112240;
        padding:18px;
        border-radius:12px;
        margin-bottom:15px;
        border-left:5px solid #4CC9F0;
        color:white;
        font-size:20px;
    ">
        Best Connectivity Zone: {best_zone}
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div style="
        background-color:#1A1F2E;
        padding:18px;
        border-radius:12px;
        margin-bottom:15px;
        border-left:5px solid #4895EF;
        color:white;
        font-size:20px;
    ">
        Weakest Connectivity Zone: {weak_zone}
    </div>
    """, unsafe_allow_html=True)

    if signal_status == "Strong":

        status_message = (
            "Current network suitable for video calls and streaming."
        )

        status_color = "#4CC9F0"

    elif signal_status == "Medium":

        status_message = (
            "Network stable for browsing and normal usage."
        )

        status_color = "#4895EF"

    else:

        status_message = (
            "Weak network detected. Possible dead zone nearby."
        )

        status_color = "#4361EE"

    st.markdown(f"""
    <div style="
        background-color:#16213E;
        padding:18px;
        border-radius:12px;
        margin-bottom:15px;
        border-left:5px solid {status_color};
        color:white;
        font-size:18px;
    ">
        {status_message}
    </div>
    """, unsafe_allow_html=True)

    # ML Accuracy

    X = data[["RSSI(dBm)", "X", "Y"]]

    y = data["Signal_Label"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42
    )

    model = DecisionTreeClassifier()

    model.fit(X_train, y_train)

    accuracy = model.score(X_test, y_test)

    st.markdown(f"""
    <div style="
        color:#94A3B8;
        font-size:16px;
        margin-top:10px;
        margin-bottom:20px;
    ">
        ML Classification Accuracy: {accuracy:.2f}
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
<div style="
    color:#94A3B8;
    font-size:13px;
    line-height:1.3;
    margin-top:5px;
">

<b>Heatmap Color Reference</b><br>

🔵 Strong Signal &nbsp;&nbsp;
🟦 Medium Signal &nbsp;&nbsp;
⚪ Weak / Dead Zone

</div>
""", unsafe_allow_html=True)

# =====================================
# RIGHT PANEL
# =====================================

with right_col:

    st.subheader("Indoor Wi-Fi Signal Distribution")

    plt.style.use("dark_background")

    heatmap_matrix = [
        [-58, -69, -64, -59, -58, -60, -58]
    ]

    fig, ax = plt.subplots(figsize=(8,3.5))

    fig.patch.set_facecolor("#0B1120")

    ax.set_facecolor("#111827")
    

    heatmap = ax.imshow(
        heatmap_matrix,
        cmap="PuBu",
        aspect="auto"
    )

    cbar = plt.colorbar(
        heatmap,
        label="Average RSSI"
    )

    cbar.ax.yaxis.label.set_color("#60A5FA")

    cbar.ax.tick_params(colors="#60A5FA")

    ax.set_xticks([0,1,2,3,4,5,6])

    ax.set_xticklabels(
        ["G1","G2","G3","G4","G5","G6","G7"],
        color="white"
    )

    ax.set_yticks([])

    ax.tick_params(colors="white")

    st.pyplot(fig)

# =====================================
# LIVE RSSI TREND GRAPH
# =====================================

st.subheader("Live RSSI Trend Monitoring")

plt.style.use("dark_background")

trend_fig, trend_ax = plt.subplots(figsize=(8,3))

trend_fig.patch.set_facecolor("#0B1120")

trend_ax.set_facecolor("#111827")

trend_ax.plot(
    st.session_state.rssi_history,
    marker='o',
    color='#4CC9F0',
    linewidth=2
)

trend_ax.set_ylabel(
    "RSSI (dBm)",
    color="white"
)

trend_ax.set_xlabel(
    "Time Sequence",
    color="white"
)

trend_ax.tick_params(colors="white")

trend_ax.grid(True, color="gray", alpha=0.3)

st.pyplot(trend_fig)

# =====================================
# DATASET
# =====================================

with st.expander("View Captured Network Dataset"):

    st.dataframe(data, height=250)
