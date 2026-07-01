import serial
import struct
import wave

# --- Settings for 4 channels ---
SAMPLES_PER_PACKET = 256
NUM_MICS = 4 
FS = 12000 # Adjust after DFSDM-clock

# Format: H=uint16 (Sync), I=uint32 (Seq), Then 1024 32-bitars integers
TOTAL_VALS = SAMPLES_PER_PACKET * NUM_MICS
PACKET_FORMAT = f"<HI{TOTAL_VALS}i" 
PACKET_SIZE = struct.calcsize(PACKET_FORMAT)

def record():
    # Adjust port as needed
    ser = serial.Serial('/dev/ttyACM1', 115200)
    last_seq = None
    recorded_data = []
    
    print(f"Loggar 32-bitars data från {NUM_MICS} mickar...")
    
    try:
        buffer = b""
        # Log 4000 packets as a good size
        while len(recorded_data) < 4000: 
            if ser.in_waiting:
                buffer += ser.read(ser.in_waiting)
                
            while len(buffer) >= PACKET_SIZE:
                # Search for Sync Word 0xABCD (gets sent as \xcd\xab beacuse Little Endian)
                idx = buffer.find(b'\xcd\xab')
                if idx == -1: 
                    buffer = b""
                    break
                if idx > 0:
                    buffer = buffer[idx:]
                    continue
                
                # Unpack
                data = struct.unpack(PACKET_FORMAT, buffer[:PACKET_SIZE])
                sync = data[0]
                seq = data[1]
                samples = data[2:] # It is now [M0, M1, M2, M3, M0, M1, M2, M3...]
                
                # Check if any lost packets
                if last_seq is not None:
                    expected = (last_seq + 1) & 0xFFFFFFFF
                    if seq != expected:
                        print(f"!!! USB packet loss!: Expected {expected}, received {seq}")
                
                last_seq = seq
                
                # Save raw data (all 4 channels) fir .wav
                recorded_data.append(struct.pack(f"<{TOTAL_VALS}i", *samples))
                buffer = buffer[PACKET_SIZE:]
                
                if len(recorded_data) % 500 == 0:
                    print(f"Hämtat {len(recorded_data)} paket...")
                    
    except KeyboardInterrupt:
        pass

    # Save as a 4-channel WAV-file
    output_file = "test_4ch_audio.wav"
    with wave.open(output_file, "wb") as wf:
        wf.setnchannels(NUM_MICS) # 4 channels
        wf.setsampwidth(4)        # 32-bit (int32)
        wf.setframerate(FS)
        wf.writeframes(b"".join(recorded_data))
    
    print(f"\nDone! File '{output_file}' created.")
    print("Open in Audacity.")

if __name__ == "__main__":
    record()