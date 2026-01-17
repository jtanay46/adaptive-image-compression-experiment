# analyze_results.py - Enhanced analysis for balanced data
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from datetime import datetime
import os
import scipy.stats as stats

class ResultsAnalyzer:
    def __init__(self):
        self.send_log = 'send_log.csv'
        self.recv_log = 'received/recv_log.csv'
        
    def load_and_clean_data(self):
        """Load and clean data, removing true outliers"""
        # Load send data
        if not os.path.exists(self.send_log):
            print(f"Send log {self.send_log} not found")
            return None
            
        send_df = pd.read_csv(self.send_log)
        send_df['send_timestamp'] = pd.to_datetime(send_df['send_timestamp'], unit='s')
        
        # Load receive data  
        if not os.path.exists(self.recv_log):
            print(f"Receive log {self.recv_log} not found")
            return None
            
        recv_df = pd.read_csv(self.recv_log)
        recv_df['recv_timestamp'] = pd.to_datetime(recv_df['recv_timestamp'], unit='s')
        
        # Merge data
        merged_df = pd.merge(send_df, recv_df, on='filename', how='inner')
        
        # Calculate metrics
        merged_df['latency'] = (merged_df['recv_timestamp'] - merged_df['send_timestamp']).dt.total_seconds()
        merged_df['throughput'] = merged_df['size'] / merged_df['latency']
        
        # Remove true outliers (beyond 3 standard deviations)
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
        # Use network_state column for proper classification
        df['compression_type'] = df['network_state'].apply(
            lambda x: 'adaptive' if x != 'static' else 'static'
        )
        
        results = {}
        
        # Group by compression type
        grouped = df.groupby('compression_type')
        
        for name, group in grouped:
            results[name] = {
                'avg_latency': group['latency'].mean(),
                'avg_throughput': group['throughput'].mean(),
                'avg_quality': group['quality'].mean(),
                'avg_size': group['size'].mean(),
                'total_images': len(group),
                'latency_std': group['latency'].std(),
                'quality_range': f"{group['quality'].min()}-{group['quality'].max()}"
            }
            
        return results
    
    def analyze_swarm_coordination(self, df):
        """Analyze swarm behavior and coordination"""
        swarm_results = {}
        
        # Group by drone_id and compression type
        for (drone_id, comp_type), group in df.groupby(['drone_id', 'compression_type']):
            key = f"drone_{drone_id}_{comp_type}"
            swarm_results[key] = {
                'avg_quality': group['quality'].mean(),
                'quality_std': group['quality'].std(),
                'avg_latency': group['latency'].mean(),
                'transmissions': len(group)
            }
        
        return swarm_results
    
    def perform_statistical_tests(self, df):
        """Perform comprehensive statistical analysis"""
        adaptive_data = df[df['network_state'] != 'static']
        static_data = df[df['network_state'] == 'static']
        
        print("\n" + "="*50)
        print("STATISTICAL ANALYSIS")
        print("="*50)
        
        # T-test for latency
        t_stat, p_value = stats.ttest_ind(adaptive_data['latency'], static_data['latency'], equal_var=False)
        print(f"Latency T-test: t={t_stat:.3f}, p={p_value:.3f}")
        
        # T-test for throughput
        t_stat_tp, p_value_tp = stats.ttest_ind(adaptive_data['throughput'], static_data['throughput'], equal_var=False)
        print(f"Throughput T-test: t={t_stat_tp:.3f}, p={p_value_tp:.3f}")
        
        # Quality variability comparison
        adaptive_quality_std = adaptive_data['quality'].std()
        static_quality_std = static_data['quality'].std()
        print(f"Quality variability - Adaptive: {adaptive_quality_std:.2f}, Static: {static_quality_std:.2f}")
        
        return {
            'latency_t_test': (t_stat, p_value),
            'throughput_t_test': (t_stat_tp, p_value_tp),
            'quality_variability': (adaptive_quality_std, static_quality_std)
        }
    
    def plot_comprehensive_analysis(self, df):
        """Create comprehensive visualization"""
        df['compression_type'] = df['network_state'].apply(
            lambda x: 'adaptive' if x != 'static' else 'static'
        )
        
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        
        # Plot 1: Latency comparison
        sns.boxplot(data=df, x='compression_type', y='latency', ax=axes[0,0])
        axes[0,0].set_title('Transmission Latency Comparison\n(Lower is Better)')
        axes[0,0].set_ylabel('Latency (seconds)')
        
        # Plot 2: Quality distribution
        sns.histplot(data=df, x='quality', hue='compression_type', 
                    multiple="dodge", bins=15, ax=axes[0,1])
        axes[0,1].set_title('Quality Level Distribution')
        axes[0,1].set_xlabel('JPEG Quality')
        
        # Plot 3: Quality vs File Size
        sns.scatterplot(data=df, x='quality', y='size', 
                       hue='compression_type', alpha=0.6, ax=axes[0,2])
        axes[0,2].set_title('Quality vs File Size Trade-off')
        axes[0,2].set_xlabel('JPEG Quality')
        axes[0,2].set_ylabel('File Size (bytes)')
        
        # Plot 4: Throughput comparison
        sns.boxplot(data=df, x='compression_type', y='throughput', ax=axes[1,0])
        axes[1,0].set_title('Throughput Comparison\n(Higher is Better)')
        axes[1,0].set_ylabel('Throughput (bytes/second)')
        
        # Plot 5: Latency vs RTT
        sns.scatterplot(data=df, x='rtt', y='latency', 
                       hue='compression_type', alpha=0.6, ax=axes[1,1])
        axes[1,1].set_title('Network RTT vs Transmission Latency')
        axes[1,1].set_xlabel('Round-Trip Time (s)')
        axes[1,1].set_ylabel('Latency (s)')
        
        # Plot 6: Drone performance comparison
        drone_metrics = df.groupby(['drone_id', 'compression_type']).agg({
            'latency': 'mean',
            'quality': 'mean',
            'size': 'mean'
        }).reset_index()
        
        sns.barplot(data=drone_metrics, x='drone_id', y='latency', 
                   hue='compression_type', ax=axes[1,2])
        axes[1,2].set_title('Average Latency by Drone ID')
        axes[1,2].set_xlabel('Drone ID')
        axes[1,2].set_ylabel('Average Latency (s)')
        
        plt.tight_layout()
        plt.savefig('compression_comparison.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def generate_detailed_report(self, results, swarm_results, stats_results):
        """Generate comprehensive report"""
        print("="*60)
        print("SWARM-AWARE ADAPTIVE COMPRESSION - COMPREHENSIVE RESULTS")
        print("="*60)
        
        for comp_type, metrics in results.items():
            print(f"\n--- {comp_type.upper()} COMPRESSION ---")
            print(f"Total transmissions: {metrics['total_images']}")
            print(f"Average latency: {metrics['avg_latency']:.3f} ± {metrics['latency_std']:.3f} seconds")
            print(f"Average throughput: {metrics['avg_throughput']:.2f} bytes/second")
            print(f"Average quality: {metrics['avg_quality']:.1f}")
            print(f"Quality range: {metrics['quality_range']}")
            print(f"Average file size: {metrics['avg_size']/1024:.1f} KB")
        
        print(f"\n--- SWARM COORDINATION ANALYSIS ---")
        for drone_key, metrics in list(swarm_results.items())[:6]:  # Show first 6
            print(f"{drone_key}: Quality {metrics['avg_quality']:.1f} ± {metrics['quality_std']:.1f}, "
                  f"Latency {metrics['avg_latency']:.3f}s, {metrics['transmissions']} transmissions")
    
    def run_analysis(self):
        """Main analysis function"""
        print("Loading and cleaning experiment data...")
        df = self.load_and_clean_data()
        
        if df is None or df.empty:
            print("No data found for analysis")
            return
        
        print(f"Analyzing {len(df)} image transmissions...")
        
        # Perform analyses
        results = self.analyze_balanced_comparison(df)
        swarm_results = self.analyze_swarm_coordination(df)
        stats_results = self.perform_statistical_tests(df)
        
        # Generate reports
        self.generate_detailed_report(results, swarm_results, stats_results)
        
        # Create plots
        print("\nGenerating comprehensive visualizations...")
        self.plot_comprehensive_analysis(df)
        
        # Save detailed results
        df.to_csv('detailed_analysis_results.csv', index=False)
        print("\nDetailed results saved to 'detailed_analysis_results.csv'")

if __name__ == "__main__":
    analyzer = ResultsAnalyzer()
    analyzer.run_analysis()
