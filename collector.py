import csv
import subprocess
import speedtest
from datetime import datetime

filename = "network_data.csv"

# Create CSV with header if not exists
try:
    with open(filename, 'x', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["Location", "RSSI(dBm)", "Ping(ms)", "Download(Mbps)", "Time"])
except FileExistsError:
    pass


# Get RSSI using netsh
def get_rssi():
    try:
        output = subprocess.check_output("netsh wlan show interfaces", shell=True).decode()
        for line in output.split("\n"):
            if "Signal" in line:
                signal_percent = int(line.split(":")[1].replace("%", "").strip())
                rssi = (signal_percent / 2) - 100
                return int(rssi)
    except:
        return -1


# Get ping
def get_ping():
    try:
        output = subprocess.check_output("ping -n 1 google.com", shell=True).decode()
        for line in output.split("\n"):
            if "Average" in line:
                ping = line.split("=")[-1].replace("ms", "").strip()
                return int(ping)
    except:
        return -1


# Get download speed
def get_speed():
    try:
        st = speedtest.Speedtest()
        st.get_best_server()
        download = st.download() / 1_000_000
        return round(download, 2)
    except:
        return -1


# Main loop
while True:
    location = input("Enter Location (G1, G2, etc): ")

    rssi = get_rssi()
    ping = get_ping()
    speed = get_speed()
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print(f"RSSI: {rssi} dBm, Ping: {ping} ms, Speed: {speed} Mbps")

    with open(filename, 'a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([location, rssi, ping, speed, current_time])

    print("Data saved\n")

    cont = input("Continue? (y/n): ")
    if cont.lower() != 'y':
        break