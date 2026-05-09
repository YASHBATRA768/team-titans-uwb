import serial
import json
import socket
import time
import math
from collections import deque
from statistics import median

# --- SETTINGS ---
SERIAL_PORT = "COM8"
BAUD_RATE = 115200
RPI_IP = "192.168.0.97"
RPI_PORT = 5005
UPDATE_FREQ = 10 

# --- UWB CONSTANTS ---
WAVELENGTH = 46.21   # mm (Channel 5)
SPACING = 20.8      # mm (Antenna gap 's')

# --- INITIALIZE ---
ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.1)
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# Data Buffers for plotting
time_stamps = deque(maxlen=100)
dist_graph, ang_graph = deque(maxlen=100), deque(maxlen=100)

# Filter Buffers (Crucial for drone stability)
dist_filter_buf = deque(maxlen=5)
ang_filter_buf = deque(maxlen=5)

filtered_dist, filtered_ang = None, None
alpha_d, alpha_a = 0.08, 0.08  # Smoothing factors



print(f"Tracking Active. Sending DEGREES to {RPI_IP}...")
start_time = time.time()
sample_count = 0

while True:
    try:
        line = ser.readline().decode(errors="ignore").strip()
        if not line or "{" not in line:
            continue

        data = json.loads(line[line.find("{"):])
        twr = data.get("TWR", {})
        
        raw_d = twr.get("D")
        raw_p = twr.get("p") if twr.get("p") is not None else twr.get("P")

        if raw_d is not None and raw_p is not None:
            current_time = time.time() - start_time
            
            # 1. DISTANCE: Convert cm to Meters
            d_val = float(raw_d) / 100.0

            # 2. ANGLE: The "Heavy Trig"
            try:
                # Convert serial phase (degrees) to radians for the formula
                p_rad = math.radians(float(raw_p)) 
                
                # Formula: theta = arcsin( (lambda * delta_phi) / (2 * pi * s) )
                ratio = (WAVELENGTH * p_rad) / (2 * math.pi * SPACING)
                ratio = max(-1.0, min(1.0, ratio)) # Prevent math crash
                
                # Calculate result in radians, but convert BACK to DEGREES immediately
                a_deg = math.degrees(math.asin(ratio))
            except:
                a_deg = 0.0

            # 3. APPLY FILTERS (Median + Low Pass)
            dist_filter_buf.append(d_val)
            ang_filter_buf.append(a_deg)

            if len(dist_filter_buf) >= 3:
                m_d = median(dist_filter_buf)
                m_a = median(ang_filter_buf)
                
                if filtered_dist is None:
                    filtered_dist, filtered_ang = m_d, m_a
                else:
                    filtered_dist += alpha_d * (m_d - filtered_dist)
                    filtered_ang += alpha_a * (m_a - filtered_ang)

                # Final values in DEGREES and METERS
                D = round(filtered_dist, 2)
                A = round(filtered_ang, 2)

                # --- 4. OUTPUTS (ALL DEGREES) ---
                
                # TERMINAL PRINT
                print(f"TELEMETRY -> D: {D}m | A: {A}° | Raw Phase: {raw_p}")

                # UDP SEND (JSON format)
                payload = json.dumps({"d": D, "a": A})
                sock.sendto(payload.encode(), (RPI_IP, RPI_PORT))

               

    except Exception as e:
        # print(f"Error: {e}")
        continue