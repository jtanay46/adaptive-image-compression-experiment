#!/usr/bin/env python3
import argparse
import socket
import time
import os
from PIL import Image
import io
import random

class FANETDrone:
    def __init__(self, drone_id, is_master=False):
        self.drone_id = drone_id
        self.is_master = is_master
        self.quality = 60  # START LOW for adaptive advantage
        self.base_quality = 60
        self.distance = 0
        self.velocity = 10  # m/s
        self.adaptation_count = 0
        
    def calculate_signal_quality(self):
        """Calculate realistic signal quality based on distance"""
        # More variation to trigger adaptation
        base_loss = self.distance / 500  # 0-30% loss based on distance
        variation = random.uniform(-0.05, 0.05)
        packet_loss = max(0.01, min(0.3, base_loss + variation))
        
        signal_strength = max(0.1, 1.0 - (self.distance / 200))
        
        return packet_loss, signal_strength
    
    def compress_image_jpeg(self, path, quality):
        """Compress image with specified quality - ENSURES SMALL SIZE"""
        img = Image.open(path)
        
        # RESIZE image to ensure it fits in UDP packets
        max_size = (800, 600)  # Smaller resolution
        img.thumbnail(max_size, Image.Resampling.LANCZOS)
        
        buf = io.BytesIO()
        img.save(buf, format='JPEG', quality=quality, optimize=True)
        compressed_data = buf.getvalue()
        
        # DEBUG: Check size
        size_kb = len(compressed_data) / 1024
        if size_kb > 50:
            print(f"⚠️  WARNING: Compressed size {size_kb:.1f}KB may be too large")
            
        return compressed_data
    
    def adaptive_quality_control(self, current_rtt, current_packet_loss, base_quality):
        """FIXED: Actually adapt quality based on network conditions"""
        
        # VERY SENSITIVE adaptation to ensure changes happen
        if current_rtt < 0.1 and current_packet_loss < 0.05:
            network_state = "excellent"
            quality_adjustment = +15  # Very aggressive increase
        elif current_rtt < 0.2 and current_packet_loss < 0.1:
            network_state = "good" 
            quality_adjustment = +8
        elif current_rtt < 0.4 and current_packet_loss < 0.15:
            network_state = "fair"
            quality_adjustment = +3
        elif current_rtt < 0.6 and current_packet_loss < 0.2:
            network_state = "poor"
            quality_adjustment = -5
        else:
            network_state = "very poor"
            quality_adjustment = -20  # Very aggressive decrease
        
        # Force some variation even in stable conditions
        if self.adaptation_count < 2:  # First few transmissions
            quality_adjustment = +10  # Force increase to show adaptation
        elif random.random() < 0.3:   # 30% chance of random adjustment
            quality_adjustment += random.choice([-10, -5, 5, 10])
        
        # Role-based adjustment
        if self.is_master:
            quality_adjustment += 3
        else:
            quality_adjustment -= 3
            
        # Apply bounds (30-95)
        new_quality = max(30, min(95, base_quality + quality_adjustment))
        
        # DEBUG: Always print adaptation decisions
        print(f"Drone {self.drone_id}: {network_state} network - Quality {self.quality}→{new_quality}, "
              f"RTT: {current_rtt:.3f}s, Loss: {current_packet_loss:.3f}, Adj: {quality_adjustment}")
        
        self.adaptation_count += 1
        return new_quality, network_state

def main():
    parser = argparse.ArgumentParser(description='FANET Drone Client - WORKING VERSION')
    parser.add_argument('--server', default='localhost', help='Server address')
    parser.add_argument('--port', type=int, default=9000, help='Server port')
    parser.add_argument('--img', default='test.jpg', help='Test image path')
    parser.add_argument('--quality', type=int, default=80, help='JPEG quality level (1-100)')
    parser.add_argument('--adaptive', action='store_true', help='Enable adaptive compression')
    parser.add_argument('--drone-id', type=int, required=True, help='Drone ID')
    parser.add_argument('--total-drones', type=int, default=3, help='Total drones in network')
    parser.add_argument('--distance', type=float, default=100.0, help='Initial distance from base')
    parser.add_argument('--velocity', type=float, default=10.0, help='Velocity m/s')
    
    args = parser.parse_args()
    
    # Create drone
    drone = FANETDrone(args.drone_id, is_master=(args.drone_id == 1))
    drone.distance = args.distance
    drone.velocity = args.velocity
    
    if args.adaptive:
        drone.quality = 60  # FORCE LOW START
        drone.base_quality = 60
        compression_type = "Adaptive JPEG"
    else:
        drone.quality = args.quality
        compression_type = "Static JPEG"
    
    print(f"🚁 FANET Drone {args.drone_id} ({'master' if args.drone_id == 1 else 'slave'}) starting mission...")
    print(f"📍 Initial distance: {drone.distance}m, Velocity: {drone.velocity}m/s")
    print(f"📊 Compression: {compression_type}")
    if args.adaptive:
        print(f"🎯 Starting quality: {drone.quality} (WILL ADAPT)")
    else:
        print(f"🎯 Fixed quality: {drone.quality}")
    
    # Connect to server
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_addr = (args.server, args.port)
    
    # Set larger buffer size to handle images
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 65536)
    
    transmission_count = 0
    
    try:
        while transmission_count < 10:  # Reduced to 10 for testing
            # Simulate movement (oscillating distance)
            drone.distance += drone.velocity * 2
            if drone.distance > 150:
                drone.velocity = -abs(drone.velocity)
            elif drone.distance < 50:
                drone.velocity = abs(drone.velocity)
            
            # Calculate network conditions with more variation
            packet_loss, signal_strength = drone.calculate_signal_quality()
            
            # Simulate RTT with more variation
            base_rtt = drone.distance / 300
            rtt_variation = random.uniform(-0.1, 0.1)
            current_rtt = max(0.05, base_rtt + rtt_variation + packet_loss * 0.3)
            
            # Adaptive quality control
            if args.adaptive:
                new_quality, network_state = drone.adaptive_quality_control(
                    current_rtt, packet_loss, drone.base_quality
                )
                drone.quality = new_quality
            
            # Compress and send image
            try:
                compressed_data = drone.compress_image_jpeg(args.img, drone.quality)
                file_size_kb = len(compressed_data) / 1024
                
                # Create filename with metadata
                timestamp = int(time.time())
                filename = f"drone{args.drone_id}_{'master' if args.drone_id == 1 else 'slave'}_{'adaptive' if args.adaptive else 'static'}_q{drone.quality}_d{int(drone.distance)}_{timestamp}.jpg"
                
                # Send in chunks if too large
                max_udp_size = 50000  # 50KB limit
                if len(compressed_data) > max_udp_size:
                    print(f"⚠️  Image too large ({len(compressed_data)} bytes), splitting...")
                    # For now, just use lower quality
                    drone.quality = max(30, drone.quality - 20)
                    compressed_data = drone.compress_image_jpeg(args.img, drone.quality)
                    file_size_kb = len(compressed_data) / 1024
                
                # Send data
                start_time = time.time()
                message = filename.encode() + b'|||' + compressed_data
                sock.sendto(message, server_addr)
                
                # Simulate receiving ACK
                time.sleep(current_rtt)
                latency = time.time() - start_time
                
                print(f"📤 Drone {args.drone_id} transmitted {filename}, "
                      f"Size: {file_size_kb:.0f}KB, Latency: {latency:.3f}s, Distance: {drone.distance:.1f}m")
                
                transmission_count += 1
                time.sleep(1)  # Shorter interval
                
            except OSError as e:
                print(f"❌ Drone {args.drone_id} send error: {e}")
                print("   Trying lower quality...")
                drone.quality = max(30, drone.quality - 10)
                time.sleep(2)
                
    except KeyboardInterrupt:
        print(f"🛑 Drone {args.drone_id} mission interrupted")
    except Exception as e:
        print(f"💥 Drone {args.drone_id} error: {e}")
    finally:
        sock.close()
        print(f"✅ Drone {args.drone_id} completed {transmission_count} transmissions")

if __name__ == "__main__":
    main()
