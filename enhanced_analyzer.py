#!/usr/bin/env python3
"""
Enhanced data analyzer for adaptive compression experiment
Provides comprehensive analysis for all three hypotheses
"""

import pandas as pd
import numpy as np
import re
import glob
from pathlib import Path

class EnhancedAnalyzer:
    def __init__(self):
        self.adaptive_data = []
        self.static_data = []
        self.parsed_data = []
        
    def parse_send_log(self, log_file="send_log.csv"):
        """Parse the main send log file"""
        try:
            df = pd.read_csv(log_file)
            print(f"Loaded {len(df)} records from {log_file}")
            return df
        except Exception as e:
            print(f"Error reading {log_file}: {e}")
            return pd.DataFrame()
    
    def parse_console_output(self):
        """Parse console output or log files for additional data"""
        log_files = glob.glob("experiment_logs/*.log") + glob.glob("*.log")
        
        if not log_files:
            print("No log files found. Using send_log.csv as primary data source.")
            return
            
        for log_file in log_files:
            try:
                with open(log_file, 'r') as f:
                    content = f.read()
                
                # Parse transmission data
                pattern = r'Drone (\d).*?transmitted.*?_q(\d+).*?Size:.*?(\d+)KB.*?Latency: ([\d.]+)s.*?Distance: ([\d.]+)m'
                matches = re.findall(pattern, content)
                
                for match in matches:
                    drone_id, quality, size_kb, latency, distance = match
                    entry = {
                        'drone_id': int(drone_id),
                        'quality': int(quality),
                        'size_kb': int(size_kb),
                        'latency': float(latency),
                        'distance': float(distance),
                        'compression': 'adaptive' if drone_id != '3' else 'static'
                    }
                    self.parsed_data.append(entry)
                    
            except Exception as e:
                print(f"Error parsing {log_file}: {e}")
    
    def load_received_files_metadata(self):
        """Extract metadata from received image files"""
        received_files = glob.glob("received/*.jpg")
        print(f"Found {len(received_files)} received image files")
        
        # Extract metadata from filenames
        for file_path in received_files:
            filename = Path(file_path).name
            # Parse filename pattern: droneX_type_qY_distance_Z_timestamp.jpg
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
                    
                    file_size = Path(file_path).stat().st_size / 1024  # KB
                    
                    entry = {
                        'drone_id': int(drone_id),
                        'quality': int(quality),
                        'distance': int(distance),
                        'file_size_kb': file_size,
                        'compression': compression,
                        'filename': filename
                    }
                    
                    if compression == 'adaptive':
                        self.adaptive_data.append(entry)
                    else:
                        self.static_data.append(entry)
                    break
    
    def balance_datasets(self):
        """Ensure equal number of trials"""
        if not self.adaptive_data or not self.static_data:
            print("No data to balance")
            return
            
        min_trials = min(len(self.adaptive_data), len(self.static_data))
        self.adaptive_data = self.adaptive_data[:min_trials]
        self.static_data = self.static_data[:min_trials]
        print(f"Balanced datasets to {min_trials} trials each")
    
    def calculate_comprehensive_stats(self):
        """Calculate statistics for all hypotheses"""
        if not self.adaptive_data or not self.static_data:
            print("Insufficient data for analysis")
            return
            
        adaptive_latencies = [x.get('latency', 0) for x in self.adaptive_data if 'latency' in x]
        static_latencies = [x.get('latency', 0) for x in self.static_data if 'latency' in x]
        
        adaptive_qualities = [x['quality'] for x in self.adaptive_data]
        static_qualities = [x['quality'] for x in self.static_data]
        
        adaptive_sizes = [x['file_size_kb'] for x in self.adaptive_data]
        static_sizes = [x['file_size_kb'] for x in self.static_data]
        
        print("\n" + "="*60)
        print("COMPREHENSIVE EXPERIMENT ANALYSIS")
        print("="*60)
        
        print(f"\nH1: LATENCY COMPARISON")
        print(f"Adaptive Compression:")
        print(f"  Trials: {len(self.adaptive_data)}")
        print(f"  Avg Latency: {np.mean(adaptive_latencies):.3f}s")
        print(f"  Std Dev: {np.std(adaptive_latencies):.3f}s")
        
        print(f"Static Compression:")
        print(f"  Trials: {len(self.static_data)}")
        print(f"  Avg Latency: {np.mean(static_latencies):.3f}s") 
        print(f"  Std Dev: {np.std(static_latencies):.3f}s")
        
        latency_diff = np.mean(static_latencies) - np.mean(adaptive_latencies)
        print(f"Latency Difference: {latency_diff:.3f}s "
              f"({'ADAPTIVE BETTER' if latency_diff > 0 else 'STATIC BETTER'})")
        
        print(f"\nH2: ADAPTATION ANALYSIS")
        print(f"Adaptive Quality Range: {min(adaptive_qualities)}-{max(adaptive_qualities)}")
        print(f"Static Quality: {static_qualities[0]} (fixed)")
        print(f"Adaptive showed dynamic adjustment: {len(set(adaptive_qualities))} different quality levels")
        
        print(f"\nH3: EFFICIENCY ANALYSIS")
        adaptive_efficiency = [q/s for q, s in zip(adaptive_qualities, adaptive_sizes)]
        static_efficiency = [q/s for q, s in zip(static_qualities, static_sizes)]
        
        print(f"Adaptive Efficiency (quality/KB): {np.mean(adaptive_efficiency):.4f}")
        print(f"Static Efficiency (quality/KB): {np.mean(static_efficiency):.4f}")
        efficiency_diff = np.mean(adaptive_efficiency) - np.mean(static_efficiency)
        print(f"Efficiency Difference: {efficiency_diff:.4f} "
              f"({'ADAPTIVE BETTER' if efficiency_diff > 0 else 'STATIC BETTER'})")
    
    def save_analysis_results(self):
        """Save cleaned data for statistical testing"""
        adaptive_df = pd.DataFrame(self.adaptive_data)
        static_df = pd.DataFrame(self.static_data)
        
        adaptive_df.to_csv('enhanced_adaptive_data.csv', index=False)
        static_df.to_csv('enhanced_static_data.csv', index=False)
        
        # Save combined data for correlation analysis
        combined_data = adaptive_df.copy()
        combined_data = pd.concat([combined_data, static_df], ignore_index=True)
        combined_data.to_csv('enhanced_combined_data.csv', index=False)
        
        print(f"\nSaved analysis files:")
        print(f"  enhanced_adaptive_data.csv - {len(adaptive_df)} records")
        print(f"  enhanced_static_data.csv - {len(static_df)} records")
        print(f"  enhanced_combined_data.csv - {len(combined_data)} records")
    
    def run_analysis(self):
        """Run complete analysis pipeline"""
        print("Starting enhanced analysis...")
        
        # Try multiple data sources
        self.parse_send_log()
        self.parse_console_output()
        self.load_received_files_metadata()
        
        if not self.adaptive_data and not self.static_data:
            print("No data found. Please ensure experiment completed successfully.")
            return
            
        self.balance_datasets()
        self.calculate_comprehensive_stats()
        self.save_analysis_results()
        
        print("\nAnalysis complete! Ready for statistical testing.")

if __name__ == "__main__":
    analyzer = EnhancedAnalyzer()
    analyzer.run_analysis()
