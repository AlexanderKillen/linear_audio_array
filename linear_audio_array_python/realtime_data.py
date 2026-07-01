#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Radar Visualizer för 4-mickars linjär matris
Logaritmisk skalning och förbättrad decay till exakt noll.
"""

import serial
import struct
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import correlate

# --- Settings ---
SAMPLES_PER_PACKET = 256
NUM_MICS = 4
FS = 12000 
SOUND_SPEED = 343.0
D = 0.12  # Distance between mic 1 and 4 (3 * 0.04m)

ALPHA = 0.15 
NOISE_THRESHOLD = 0.015 

TOTAL_VALS = SAMPLES_PER_PACKET * NUM_MICS
PACKET_FORMAT = f"<HI{TOTAL_VALS}i"
PACKET_SIZE = struct.calcsize(PACKET_FORMAT)

def get_direction():
    # Close old windows
    plt.close('all')
    
    try:
        ser = serial.Serial('/dev/ttyACM2', 115200, timeout=0.1)
    except Exception as e:
        print(f"Kunde inte öppna porten: {e}")
        return

    # Init plot
    plt.ion()
    fig, ax = plt.subplots(subplot_kw={'projection': 'polar'})
    line, = ax.plot([], [], 'ro', markersize=12, markeredgecolor='black', alpha=0.8)
    
    ax.set_theta_zero_location('N') 
    ax.set_thetamin(-90)
    ax.set_thetamax(90)
    ax.set_ylim(0, 1)
    ax.set_title("Ljudradar (Logaritmisk skala)", va='bottom')

    buffer = b""
    
    # Define outside loop for decay to work
    current_theta = 0.0 
    current_radius = 0.0 

    print("Make some continious noise and see on plot...")

    try:
        # Loop as long plot is open
        while plt.fignum_exists(fig.number):
            if ser.in_waiting:
                buffer += ser.read(ser.in_waiting)
                
            if len(buffer) >= PACKET_SIZE:
                idx = buffer.find(b'\xcd\xab')
                if idx == -1:
                    buffer = b""
                    continue
                if idx > 0:
                    buffer = buffer[idx:]
                    continue
                
                # 1. Unpack data
                data = struct.unpack(PACKET_FORMAT, buffer[:PACKET_SIZE])
                samples = np.array(data[2:], dtype=np.float32)
                samples = samples.reshape(-1, NUM_MICS) / (2**31)
                
                ch1 = samples[:, 0]
                ch4 = samples[:, 3]
                amplitude = np.max(np.abs(samples))
                
                if amplitude > NOISE_THRESHOLD:
                    # 2. Calculate direction
                    ch1_clean = ch1 - np.mean(ch1)  
                    ch4_clean = ch4 - np.mean(ch4)
                    corr = correlate(ch1_clean, ch4_clean, mode='full')
                    lags = np.arange(-len(ch1_clean) + 1, len(ch1_clean))
                    
                    peak_idx = np.argmax(corr)
                    if 0 < peak_idx < len(corr) - 1:
                        y1, y2, y3 = corr[peak_idx-1], corr[peak_idx], corr[peak_idx+1]
                        denom = (y1 - 2*y2 + y3)
                        midpoint = 0.5 * (y1 - y3) / denom if abs(denom) > 1e-9 else 0
                        delay_samples = lags[peak_idx] + midpoint
                    else:
                        delay_samples = lags[peak_idx]
                    
                    tau = delay_samples / FS
                    sin_theta = np.clip((tau * SOUND_SPEED) / D, -1.0, 1.0)
                    new_theta = np.arcsin(sin_theta)
                    
                    # Smoothing for angle
                    current_theta = (ALPHA * new_theta) + ((1 - ALPHA) * current_theta)
                    
                    # 3. Log scaling for radius
                    db_val = 20 * np.log10(amplitude + 1e-9) 
                    target_radius = np.clip((db_val + 60) / 45, 0.0, 0.95)
                    
                    # Smoothing for radius
                    current_radius = (0.3 * target_radius) + (0.7 * current_radius)
                    
                else:
                    # 4. Quiet: Decay towards zero
                    current_radius *= 0.8 
                    current_theta *= 0.8
                    
                    # Force towards zero if close enough
                    if current_radius < 0.01:
                        current_radius = 0.0
                        current_theta = 0.0

                # 5. Update graph
                line.set_data([current_theta], [current_radius])
                fig.canvas.draw_idle()
                plt.pause(0.001)
                
                buffer = buffer[PACKET_SIZE:]
            else:
                # Little pause
                plt.pause(0.01)

    except KeyboardInterrupt:
        print("\nAvbryter...")
    finally:
        ser.close()
        plt.close('all')

if __name__ == "__main__":
    get_direction()