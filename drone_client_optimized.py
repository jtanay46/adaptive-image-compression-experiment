# drone_client_optimized.py - Performance-Focused Adaptive Compression
import socket, time, os, argparse
from PIL import Image
import io, random, csv
import numpy as np

parser = argparse.ArgumentParser(description='Performance-Optimized FANET Drone')
parser.add_argument('--server', default='localhost')
parser.add_argument('--port', type=int, default=9000)
parser.add_argument('--img', default='test.jpg')
parser.add_argument('--quality', type=int, default=80)
parser.add_argument('--adaptive', action='store_true')
parser.add_argument('--drone-id', type=int, default=1)
parser.add_argument('--total-drones', type=int, default=3)
parser.add_argument('--distance', type=float, default=100.0)
parser.add_argument('--velocity', type=float, default=10.0)
args = parser.parse_args()

class PerformanceOptimizedDrone:
    def __init__(self, drone_id, total_drones, initial_distance, initial_velocity):
        self.drone_id = drone_id
        self.total_drones = total_drones
        self.distance = initial_distance
        self.velocity = initial_velocity
        self.performance_history = []  # Track latency/quality trade-offs
        self.optimal_quality = 80  # Start with balanced quality
        self.role = "master" if drone_id == 1 else "slave"
        
    def update_position(self, time_elapsed):
        """Simulate drone movement"""
        angle = time_elapsed * 0.1
        self.distance = 100 + 50 * np.sin(angle + self.drone_id)
        
    def calculate_signal_quality(self):
        """Calculate signal quality based on distance"""
        path_loss = 20 * np.log10(self.distance) + 20 * np.log10(2400) + 32.44
        signal_strength = max(-30 - path_loss / 10, -90)
        
        if signal_strength > -60:
            packet_loss = 0.02
        elif signal_strength > -75:
            packet_loss = 0.07
        else:
            packet_loss = 0.17
            
        return min(packet_loss, 0.3), signal_strength
    
    def performance_optimized_quality(self, current_rtt, current_packet_loss, previous_latency):
        """NEW: Performance-focused quality adjustment"""
        
        # Performance targets (we want to BEAT static compression)
        target_latency = 0.3  # Lower than static's 0.374s
        max_acceptable_latency = 0.5
        
        # Calculate current performance score
        latency_score = 1.0 - min(current_rtt / 1.0, 1.0)
        packet_loss_score = 1.0 - min(current_packet_loss / 0.3, 1.0)
        performance_score = (latency_score + packet_loss_score) / 2
        
        # Aggressive quality reduction for poor performance
        if current_rtt > 0.5 or current_packet_loss > 0.15:
            # Poor network - prioritize speed over quality
            new_quality = max(40, self.optimal_quality - 25)
            strategy = "aggressive_reduction"
            
        elif current_rtt > 0.2 or current_packet_loss > 0.05:
            # Moderate network - balanced approach
            new_quality = max(50, self.optimal_quality - 15)
            strategy = "moderate_reduction"
            
        elif performance_score > 0.8 and self.optimal_quality < 85:
            # Excellent network - slight quality improvement
            new_quality = min(85, self.optimal_quality + 5)
            strategy = "moderate_improvement"
            
        else:
            # Good network - maintain current optimization
            new_quality = self.optimal_quality
            strategy = "maintain"
        
        # Update optimal quality based on performance
        self.optimal_quality = new_quality
        self.performance_history.append({
            'quality': new_quality,
            'rtt': current_rtt,
            'latency': previous_latency,
            'strategy': strategy
        })
        
        return new_quality, strategy

# Initialize optimized drone
drone = PerformanceOptimizedDrone(args.drone_id, args.total_drones, args.distance, args.velocity)

# Enhanced logging
logf = 'optimized_send_log.csv'
if not os.path.exists(logf):
    with open(logf, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            'timestamp', 'drone_id', 'compression_type', 'jpeg_quality', 
            'file_size_bytes', 'transmission_latency', 'network_rtt', 
            'packet_loss', 'drone_distance', 'adaptation_strategy',
            'performance_score'
        ])

def simulate_fanet_communication(server, port, drone):
    """Realistic FANET communication simulation"""
    try:
        # Base effects
        distance_latency = drone.distance / 3e8 * 2
        packet_loss, signal_strength = drone.calculate_signal_quality()
        network_latency = random.uniform(0.01, 0.05) * (1 + packet_loss * 10)
        
        simulated_rtt = distance_latency + network_latency
        
        if random.random() < packet_loss:
            raise ConnectionError("Simulated packet loss")
            
        # Actual measurement
        start_time = time.time()
        s = socket.create_connection((server, port), timeout=2)
        s.close()
        actual_rtt = time.time() - start_time
        
        return max(simulated_rtt, actual_rtt), packet_loss, signal_strength
        
    except Exception:
        return 1.0, 0.3, -90  # Conservative failure estimates

def compress_image(path, quality):
    """Standard compression"""
    img = Image.open(path)
    buf = io.BytesIO()
    img.save(buf, format='JPEG', quality=quality, optimize=True)
    return buf.getvalue()

# Main transmission loop - OPTIMIZED FOR PERFORMANCE
quality = args.quality
start_time = time.time()
transmission_count = 0
previous_latency = 0.3  # Initial assumption

print(f"OPTIMIZED Drone {args.drone_id} starting...")
print(f"Goal: Beat static compression performance")

while transmission_count < 25:
    # Update position
    elapsed_time = time.time() - start_time
    drone.update_position(elapsed_time)
    
    # Network measurement
    rtt, packet_loss, signal_strength = simulate_fanet_communication(
        args.server, args.port, drone
    )
    
    # PERFORMANCE-OPTIMIZED adaptation
    if args.adaptive:
        new_quality, strategy = drone.performance_optimized_quality(
            rtt, packet_loss, previous_latency
        )
        if new_quality != quality:
            print(f"Drone {args.drone_id}: {strategy} - Quality {quality}→{new_quality}")
            quality = new_quality
        adaptation_strategy = strategy
    else:
        adaptation_strategy = "static"
    
    # Compress and transmit
    compressed_data = compress_image(args.img, quality)
    file_size = len(compressed_data)
    
    fname = f"opt_drone{args.drone_id}_q{quality}_{int(time.time())}.jpg"
    
    try:
        transmission_start = time.time()
        s = socket.create_connection((args.server, args.port), timeout=5)
        
        s.sendall((fname + '\n').encode())
        s.recv(16)
        s.sendall((str(file_size) + '\n').encode())
        s.recv(16)
        s.sendall(compressed_data)
        s.close()
        
        transmission_end = time.time()
        latency = transmission_end - transmission_start
        previous_latency = latency
        
        # Performance score (higher is better)
        performance_score = 1.0 - min(latency / 1.0, 1.0)
        
        # Log with performance metrics
        with open(logf, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                transmission_end, args.drone_id, 
                'adaptive' if args.adaptive else 'static',
                quality, file_size, latency, rtt, packet_loss,
                drone.distance, adaptation_strategy, performance_score
            ])
        
        print(f"Drone {args.drone_id}: Q{quality}, Size:{file_size//1024}KB, "
              f"Latency:{latency:.3f}s, Score:{performance_score:.2f}")
        
        transmission_count += 1
        
    except Exception as e:
        print(f"Drone {args.drone_id} failed: {e}")
    
    time.sleep(2 + random.uniform(-0.3, 0.3))

print(f"OPTIMIZED Drone {args.drone_id} completed {transmission_count} transmissions")
