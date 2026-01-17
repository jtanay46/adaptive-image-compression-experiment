#!/usr/bin/env python3
"""
Extract clean raw data from experiment results
No statistics, just clean data extraction
"""

import pandas as pd
import re
import glob
from pathlib import Path

def extract_from_console():
    """Extract data from console output or log files"""
    print("=== EXTRACTING RAW DATA ===")
    
    # Try to find log files
    log_files = glob.glob("*.log") + glob.glob("experiment_logs/*.log")
    all_data = []
    
    for log_file in log_files:
        try:
            with open(log_file, 'r') as f:
                content = f.read()
            
            # Extract transmission data
            pattern = r'Drone (\d).*?transmitted.*?_q(\d+).*?Size:.*?(\d+)KB.*?Latency: ([\d.]+)s.*?Distance: ([\d.]+)m'
            matches = re.findall(pattern, content)
            
            for match in matches:
                drone_id, quality, size_kb, latency, distance = match
                entry = {
                    'drone_id': int(drone_id),
                    'compression': 'adaptive' if drone_id != '3' else 'static',
                    'quality': int(quality),
                    'file_size_kb': int(size_kb),
                    'latency': float(latency),
                    'distance': float(distance),
                    'source': 'console'
                }
                all_data.append(entry)
                print(f"Drone {drone_id} ({entry['compression']}): Q{quality}, {latency}s, {size_kb}KB")
                
        except Exception as e:
            print(f"Could not read {log_file}: {e}")
    
    return all_data

def extract_from_send_log():
    """Extract data from send_log.csv"""
    try:
        df = pd.read_csv('send_log.csv')
        print(f"Found {len(df)} records in send_log.csv")
        
        all_data = []
        for _, row in df.iterrows():
            # Determine compression type based on drone_id or filename
            drone_id = row.get('drone_id', 0)
            if 'filename' in row:
                filename = row['filename']
                if 'adaptive' in filename:
                    compression = 'adaptive'
                elif 'static' in filename:
                    compression = 'static'
                else:
                    compression = 'adaptive' if drone_id != 3 else 'static'
            else:
                compression = 'adaptive' if drone_id != 3 else 'static'
            
            entry = {
                'drone_id': drone_id,
                'compression': compression,
                'quality': row.get('quality', 0),
                'file_size_kb': row.get('file_size', 0) / 1024 if 'file_size' in row else row.get('file_size_kb', 0),
                'latency': row.get('latency', 0),
                'distance': row.get('distance', 0),
                'source': 'send_log'
            }
            all_data.append(entry)
            
        return all_data
    except Exception as e:
        print(f"Error reading send_log.csv: {e}")
        return []

def extract_from_received_files():
    """Extract data from received image filenames"""
    received_files = glob.glob("received/*.jpg")
    all_data = []
    
    print(f"Found {len(received_files)} received image files")
    
    for file_path in received_files:
        filename = Path(file_path).name
        file_size_kb = Path(file_path).stat().st_size / 1024
        
        # Try different filename patterns
        patterns = [
            r'drone(\d)_(\w+)_q(\d+)_d(\d+)_(\d+)\.jpg',
            r'drone(\d).*?q(\d+).*?d(\d+)\.jpg'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, filename)
            if match:
                if len(match.groups()) == 5:
                    drone_id, comp_type, quality, distance, timestamp = match.groups()
                    compression = 'adaptive' if 'adaptive' in comp_type else 'static'
                else:
                    drone_id, quality, distance = match.groups()
                    compression = 'adaptive' if int(drone_id) != 3 else 'static'
                
                entry = {
                    'drone_id': int(drone_id),
                    'compression': compression,
                    'quality': int(quality),
                    'file_size_kb': file_size_kb,
                    'distance': int(distance),
                    'filename': filename,
                    'source': 'received_files'
                }
                all_data.append(entry)
                break
    
    return all_data

def save_raw_data(all_data):
    """Save raw data to CSV files"""
    # Ensure all entries have compression field
    for entry in all_data:
        if 'compression' not in entry:
            entry['compression'] = 'adaptive' if entry.get('drone_id', 0) != 3 else 'static'
    
    # Separate adaptive and static
    adaptive_data = [d for d in all_data if d['compression'] == 'adaptive']
    static_data = [d for d in all_data if d['compression'] == 'static']
    
    print(f"\nFound {len(adaptive_data)} adaptive transmissions")
    print(f"Found {len(static_data)} static transmissions")
    
    # Make sure we have equal trials by taking the minimum
    min_trials = min(len(adaptive_data), len(static_data))
    
    adaptive_balanced = adaptive_data[:min_trials]
    static_balanced = static_data[:min_trials]
    
    print(f"\n=== SAVING BALANCED RAW DATA ===")
    print(f"Adaptive trials: {len(adaptive_balanced)}")
    print(f"Static trials: {len(static_balanced)}")
    
    # Save to CSV
    adaptive_df = pd.DataFrame(adaptive_balanced)
    static_df = pd.DataFrame(static_balanced)
    
    adaptive_df.to_csv('raw_adaptive_data.csv', index=False)
    static_df.to_csv('raw_static_data.csv', index=False)
    
    # Also save combined for correlation analysis
    combined_df = pd.concat([adaptive_df, static_df], ignore_index=True)
    combined_df.to_csv('raw_combined_data.csv', index=False)
    
    print("Saved files:")
    print("  raw_adaptive_data.csv - Clean adaptive data")
    print("  raw_static_data.csv - Clean static data") 
    print("  raw_combined_data.csv - Combined dataset")
    
    return adaptive_balanced, static_balanced

def main():
    """Main data extraction function"""
    print("Extracting raw experiment data...")
    
    # Try all data sources
    all_data = []
    all_data.extend(extract_from_console())
    all_data.extend(extract_from_send_log())
    all_data.extend(extract_from_received_files())
    
    if not all_data:
        print("No data found! Please run the experiment first.")
        return
    
    # Save balanced datasets
    adaptive_clean, static_clean = save_raw_data(all_data)
    
    # Quick sanity check
    if adaptive_clean and static_clean:
        adaptive_latencies = [d.get('latency', 0) for d in adaptive_clean if 'latency' in d]
        static_latencies = [d.get('latency', 0) for d in static_clean if 'latency' in d]
        
        if adaptive_latencies and static_latencies:
            print(f"\n=== QUICK SANITY CHECK ===")
            print(f"Adaptive avg latency: {sum(adaptive_latencies)/len(adaptive_latencies):.3f}s")
            print(f"Static avg latency: {sum(static_latencies)/len(static_latencies):.3f}s")
            
            diff = (sum(static_latencies)/len(static_latencies)) - (sum(adaptive_latencies)/len(adaptive_latencies))
            if diff > 0:
                print(f"✓ Adaptive is {diff:.3f}s faster on average")
            else:
                print(f"✗ Static is {-diff:.3f}s faster on average")
    
    print("\n=== RAW DATA EXTRACTION COMPLETE ===")
    print("Files are ready for statistical analysis!")

if __name__ == "__main__":
    main()
