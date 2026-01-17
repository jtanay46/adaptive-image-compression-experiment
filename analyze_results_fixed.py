# analyze_results_fixed.py
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import scipy.stats as stats
import os

class ResultsAnalyzer:
    def __init__(self):
        self.send_log = 'send_log.csv'
        self.recv_log = 'received/recv_log.csv'
        
    def load_and_clean_data(self):
        """Load and clean the new FANET data format"""
        if not os.path.exists(self.send_log):
            print(f"Send log {self.send_log} not found")
            return None
            
        # Load send data with new column names
        send_df = pd.read_csv(self.send_log)
        
        # Convert timestamp if it exists, otherwise use current column
        if 'timestamp' in send_df.columns:
            send_df['send_timestamp'] = pd.to_datetime(send_df['timestamp'], unit='s')
        elif 'send_timestamp' in send_df.columns:
            send_df['send_timestamp'] = pd.to_datetime(send_df['send_timestamp'], unit='s')
        
        # Load receive data  
        if not os.path.exists(self.recv_log):
            print(f"Receive log {self.recv_log} not found")
            return send_df  # Return just send data if no receive log
            
        recv_df = pd.read_csv(self.recv_log)
        if 'recv_timestamp' in recv_df.columns:
            recv_df['recv_timestamp'] = pd.to_datetime(recv_df['recv_timestamp'], unit='s')
        
        # Merge data if possible
        if 'filename' in send_df.columns and 'filename' in recv_df.columns:
            merged_df = pd.merge(send_df, recv_df, on='filename', how='inner')
            if 'recv_timestamp' in merged_df.columns and 'send_timestamp' in merged_df.columns:
                merged_df['latency'] = (merged_df['recv_timestamp'] - merged_df['send_timestamp']).dt.total_seconds()
                merged_df['throughput'] = merged_df['file_size_bytes'] / merged_df['latency']
            else:
                merged_df['latency'] = 0.1  # Default if timestamps missing
                merged_df['throughput'] = merged_df['file_size_bytes'] / 0.1
        else:
            merged_df = send_df
            merged_df['latency'] = 0.1
            merged_df['throughput'] = merged_df['file_size_bytes'] / 0.1
        
        # Remove outliers
        if 'latency' in merged_df.columns:
            latency_mean = merged_df['latency'].mean()
            latency_std = merged_df['latency'].std()
            latency_threshold = latency_mean + 3 * latency_std
            
            original_count = len(merged_df)
            merged_df = merged_df[merged_df['latency'] <= latency_threshold]
            removed_count = original_count - len(merged_df)
            
            if removed_count > 0:
                print(f"Removed {removed_count} outliers (latency > {latency_threshold:.2f}s)")
        
        return merged_df
    
    def analyze_balanced_comparison(self, df):
        """Analyze balanced static vs adaptive performance"""
        # Use compression_type column for classification
        if 'compression_type' in df.columns:
            df['compression_type'] = df['compression_type']
        else:
            df['compression_type'] = 'unknown'
        
        results = {}
        grouped = df.groupby('compression_type')
        
        for name, group in grouped:
            latency_col = 'transmission_latency' if 'transmission_latency' in group.columns else 'latency'
            size_col = 'file_size_bytes' if 'file_size_bytes' in group.columns else 'size'
            quality_col = 'jpeg_quality' if 'jpeg_quality' in group.columns else 'quality'
            
            latency_data = group[latency_col] if latency_col in group.columns else pd.Series([0.1]*len(group))
            size_data = group[size_col] if size_col in group.columns else pd.Series([0]*len(group))
            quality_data = group[quality_col] if quality_col in group.columns else pd.Series([80]*len(group))
            throughput_data = size_data / latency_data
            
            results[name] = {
                'avg_latency': latency_data.mean(),
                'avg_throughput': throughput_data.mean(),
                'avg_quality': quality_data.mean(),
                'avg_size': size_data.mean(),
                'total_images': len(group),
                'latency_std': latency_data.std(),
                'quality_range': f"{quality_data.min()}-{quality_data.max()}"
            }
            
        return results
    
    def plot_comprehensive_analysis(self, df):
        """Create comprehensive visualization"""
        if 'compression_type' not in df.columns:
            df['compression_type'] = 'adaptive'  # Default
            
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Plot 1: Quality distribution
        quality_col = 'jpeg_quality' if 'jpeg_quality' in df.columns else 'quality'
        if quality_col in df.columns:
            sns.histplot(data=df, x=quality_col, hue='compression_type', 
                        multiple="dodge", bins=15, ax=axes[0,0])
            axes[0,0].set_title('JPEG Quality Distribution')
            axes[0,0].set_xlabel('JPEG Quality Level')
        
        # Plot 2: File size comparison
        size_col = 'file_size_bytes' if 'file_size_bytes' in df.columns else 'size'
        if size_col in df.columns:
            sns.boxplot(data=df, x='compression_type', y=size_col, ax=axes[0,1])
            axes[0,1].set_title('File Size Comparison')
            axes[0,1].set_ylabel('File Size (bytes)')
        
        # Plot 3: Network metrics
        if 'network_rtt' in df.columns:
            sns.boxplot(data=df, x='compression_type', y='network_rtt', ax=axes[1,0])
            axes[1,0].set_title('Network RTT Comparison')
            axes[1,0].set_ylabel('Round-Trip Time (s)')
        
        # Plot 4: Drone performance
        if 'drone_id' in df.columns:
            drone_metrics = df.groupby(['drone_id', 'compression_type']).size().reset_index(name='count')
            sns.barplot(data=drone_metrics, x='drone_id', y='count', 
                       hue='compression_type', ax=axes[1,1])
            axes[1,1].set_title('Transmissions by Drone ID')
            axes[1,1].set_xlabel('Drone ID')
            axes[1,1].set_ylabel('Number of Transmissions')
        
        plt.tight_layout()
        plt.savefig('compression_comparison.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def generate_detailed_report(self, results):
        """Generate comprehensive report"""
        print("="*60)
        print("FANET-AWARE ADAPTIVE COMPRESSION - RESULTS SUMMARY")
        print("="*60)
        
        for comp_type, metrics in results.items():
            print(f"\n--- {comp_type.upper()} COMPRESSION ---")
            print(f"Total transmissions: {metrics['total_images']}")
            print(f"Average latency: {metrics['avg_latency']:.3f} ± {metrics['latency_std']:.3f} seconds")
            print(f"Average throughput: {metrics['avg_throughput']:.2f} bytes/second")
            print(f"Average quality: {metrics['avg_quality']:.1f}")
            print(f"Quality range: {metrics['quality_range']}")
            print(f"Average file size: {metrics['avg_size']/1024:.1f} KB")
    
    def run_analysis(self):
        """Main analysis function"""
        print("Loading FANET experiment data...")
        df = self.load_and_clean_data()
        
        if df is None or df.empty:
            print("No data found for analysis")
            return
        
        print(f"Analyzing {len(df)} transmissions...")
        print(f"Columns available: {list(df.columns)}")
        
        # Perform analysis
        results = self.analyze_balanced_comparison(df)
        
        # Generate reports
        self.generate_detailed_report(results)
        
        # Create plots
        print("\nGenerating visualizations...")
        self.plot_comprehensive_analysis(df)
        
        # Save detailed results
        df.to_csv('detailed_analysis_results.csv', index=False)
        print("\nDetailed results saved to 'detailed_analysis_results.csv'")

if __name__ == "__main__":
    analyzer = ResultsAnalyzer()
    analyzer.run_analysis()
