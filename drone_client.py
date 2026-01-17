# drone_client.py - FANET-Aware Adaptive Compression
import socket, time, os, argparse
from PIL import Image
import io, random, csv
import numpy as np

parser = argparse.ArgumentParser(description='FANET Drone Simulation with Adaptive Compression')
parser.add_argument('--server', default='localhost', help='Ground Control Station IP')
parser.add_argument('--port', type=int, default=9000, help='GCS Port')
parser.add_argument('--img', default='test.jpg', help='Test image for transmission')
parser.add_argument('--quality', type=int, default=80, help='JPEG quality level (1-100)')
parser.add_argument('--adaptive', action='store_true', help='Enable adaptive compression')
parser.add_argument('--drone-id', type=int, default=1, help='Unique drone identifier')
parser.add_argument('--total-drones', type=int, default=3, help='Swarm size for coordination')
parser.add_argument('--distance', type=float, default=100.0, help='Simulated distance from GCS (meters)')
parser.add_argument('--velocity', type=float, default=10.0, help='Simulated velocity (m/s)')
args = parser.parse_args()

class FANETDrone:
    def __init__(self, drone_id, total_drones, initial_distance, initial_velocity):
        self.drone_id = drone_id
        self.total_drones = total_drones
        self.distance = initial_distance  # meters from GCS
        self.velocity = initial_velocity  # m/s
        self.position_history = []
        self.rtt_history = []
        self.role = "master" if drone_id == 1 else "slave"  # FANET hierarchy
        
        # FANET communication parameters
        self.communication_range = 500  # meters
        self.packet_loss_baseline = 0.02  # 2% baseline loss
        
    def update_position(self, time_elapsed):
        """Simulate drone movement for dynamic network conditions"""
        # Simple circular patrol pattern
        angle = time_elapsed * 0.1  # radians per second
        self.distance = 100 + 50 * np.sin(angle + self.drone_id)
        self.position_history.append(self.distance)
        
    def calculate_signal_quality(self):
        """Calculate signal quality based on distance and environment"""
        # Free space path loss model (simplified)
        path_loss = 20 * np.log10(self.distance) + 20 * np.log10(2400) + 32.44  # 2.4 GHz
        signal_strength = max(-30 - path_loss / 10, -90)  # dBm
        
        # Convert to packet loss probability
        if signal_strength > -60:
            packet_loss = self.packet_loss_baseline
        elif signal_strength > -75:
            packet_loss = self.packet_loss_baseline + 0.05
        else:
            packet_loss = self.packet_loss_baseline + 0.15
            
        return min(packet_loss, 0.3), signal_strength
    
    def compress_image_jpeg(self, path, quality):
        """
        JPEG Compression using standard Discrete Cosine Transform (DCT)
        Implements baseline JPEG standard (ISO/IEC 10918-1)
        """
        img = Image.open(path)
        buf = io.BytesIO()
        
        # Standard JPEG compression with specified quality
        # Quality parameter adjusts quantization tables in DCT process
        img.save(buf, format='JPEG', quality=quality, optimize=True)
        
        compressed_data = buf.getvalue()
        compression_ratio = os.path.getsize(path) / len(compressed_data)
        
        return compressed_data, compression_ratio
    
    def adaptive_quality_control(self, current_rtt, current_packet_loss, base_quality):
        """FANET-aware adaptive quality adjustment"""
        # Network condition assessment
        if current_rtt < 0.1 and current_packet_loss < 0.05:
            network_state = "excellent"
            quality_adjustment = +5
        elif current_rtt < 0.3 and current_packet_loss < 0.1:
            network_state = "good" 
            quality_adjustment = 0
        elif current_rtt < 0.8 and current_packet_loss < 0.2:
            network_state = "fair"
            quality_adjustment = -10
        else:
            network_state = "poor"
            quality_adjustment = -20
        
        # Role-based quality adjustment (master gets priority)
        if self.role == "master":
            quality_adjustment += 5
        
        # Distance-based adjustment
        if self.distance > 200:
            quality_adjustment -= 5
        
        new_quality = max(30, min(95, base_quality + quality_adjustment))
        
        return new_quality, network_state

# Initialize FANET drone
drone = FANETDrone(args.drone_id, args.total_drones, args.distance, args.velocity)

# Initialize CSV logging with FANET metrics
logf = 'send_log.csv'
if not os.path.exists(logf):
    with open(logf, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            'timestamp', 'drone_id', 'drone_role', 'filename', 'compression_type',
            'jpeg_quality', 'file_size_bytes', 'compression_ratio', 
            'transmission_latency', 'network_rtt', 'packet_loss',
            'drone_distance', 'signal_strength', 'network_state'
        ])

def simulate_fanet_communication(server, port, drone):
    """Simulate FANET communication with distance-based effects"""
    try:
        # Base latency from distance
        distance_latency = drone.distance / 3e8 * 2  # Speed of light round trip
        
        # Signal quality effects
        packet_loss, signal_strength = drone.calculate_signal_quality()
        
        # Variable latency from network conditions
        network_latency = random.uniform(0.01, 0.05) * (1 + packet_loss * 10)
        
        # Total simulated RTT
        simulated_rtt = distance_latency + network_latency
        
        # Simulate packet loss
        if random.random() < packet_loss:
            raise ConnectionError("Simulated packet loss in FANET")
            
        # Actual connection attempt
        start_time = time.time()
        s = socket.create_connection((server, port), timeout=2)
        s.close()
        actual_rtt = time.time() - start_time
        
        # Combine simulated and actual measurements
        final_rtt = max(simulated_rtt, actual_rtt)
        
        return final_rtt, packet_loss, signal_strength
        
    except Exception as e:
        # FANET connection failure simulation
        return 2.0, 0.5, -90  # High latency, 50% packet loss, poor signal

# Main transmission loop
quality = args.quality
start_time = time.time()
transmission_count = 0

print(f"FANET Drone {args.drone_id} ({drone.role}) starting mission...")
print(f"Initial distance: {drone.distance}m, Velocity: {drone.velocity}m/s")
print(f"Compression: {'Adaptive JPEG' if args.adaptive else 'Static JPEG'}")

while transmission_count < 25:  # Fixed number for balanced data
    # Update drone position
    elapsed_time = time.time() - start_time
    drone.update_position(elapsed_time)
    
    # Simulate FANET communication
    rtt, packet_loss, signal_strength = simulate_fanet_communication(
        args.server, args.port, drone
    )
    
    # Adaptive quality adjustment
    if args.adaptive:
        new_quality, network_state = drone.adaptive_quality_control(
            rtt, packet_loss, quality
        )
        if new_quality != quality:
            print(f"Drone {args.drone_id}: {network_state} network - "
                  f"Quality {quality}→{new_quality}, RTT: {rtt:.3f}s, "
                  f"Distance: {drone.distance:.1f}m")
            quality = new_quality
    else:
        network_state = "static"
    
    # JPEG compression
    compressed_data, compression_ratio = drone.compress_image_jpeg(args.img, quality)
    
    # Create descriptive filename
    fname = (f"drone{args.drone_id}_{drone.role}_"
             f"{'adaptive' if args.adaptive else 'static'}_"
             f"q{quality}_d{int(drone.distance)}_{int(time.time())}.jpg")
    
    # Transmission attempt
    try:
        transmission_start = time.time()
        s = socket.create_connection((args.server, args.port), timeout=5)
        
        # Send metadata
        s.sendall((fname + '\n').encode())
        s.recv(16)  # ACK
        
        s.sendall((str(len(compressed_data)) + '\n').encode())
        s.recv(16)  # ACK
        
        # Send compressed image data
        s.sendall(compressed_data)
        s.close()
        
        transmission_end = time.time()
        latency = transmission_end - transmission_start
        
        # Log comprehensive FANET metrics
        with open(logf, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                transmission_end, args.drone_id, drone.role, fname,
                'adaptive' if args.adaptive else 'static', quality,
                len(compressed_data), compression_ratio, latency, rtt,
                packet_loss, drone.distance, signal_strength, network_state
            ])
        
        print(f"Drone {args.drone_id} transmitted {fname}, "
              f"Size: {len(compressed_data)//1024}KB, "
              f"Latency: {latency:.3f}s, Distance: {drone.distance:.1f}m")
        
        transmission_count += 1
        
    except Exception as e:
        print(f"Drone {args.drone_id} transmission failed: {e}")
    
    # FANET-appropriate transmission interval
    time.sleep(2 + random.uniform(-0.5, 0.5))  # Jitter simulation

print(f"Drone {args.drone_id} completed {transmission_count} FANET transmissions")
