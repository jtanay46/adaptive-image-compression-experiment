# combined_analysis.py
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import scipy.stats as stats
import os

class CombinedResultsAnalyzer:
    def __init__(self):
        self.combined_log = 'combined_send_log.csv'
        
    def load_combined_data(self):
        """Load the combined FANET data"""
        if not os.path.exists(self.combined_log):
            print(f"Combined log {self.combined_log} not found")
            return None
            
        df = pd.read_csv(self.combined_log)
        print(f"Loaded {len(df)} total transmissions")
        return df
    
    def analyze_comprehensive_results(self, df):
        """Comprehensive analysis of FANET data"""
        print("="*60)
        print("COMPREHENSIVE FANET COMPRESSION ANALYSIS")
        print("="*60)
        
        # Basic statistics
        print(f"\n--- OVERVIEW ---")
        print(f"Total transmissions: {len(df)}")
        print(f"Unique drones: {df['drone_id'].nunique()}")
        print(f"Data collection period: {len(df)} transmissions")
        
        # Compression type analysis
        print(f"\n--- COMPRESSION TYPES ---")
        comp_stats = df.groupby('compression_type').agg({
            'jpeg_quality': ['count', 'mean', 'std', 'min', 'max'],
            'file_size_bytes': 'mean',
            'transmission_latency': 'mean',
            'network_rtt': 'mean'
        }).round(3)
        print(comp_stats)
        
        # Network state analysis
        print(f"\n--- NETWORK CONDITIONS ---")
        network_stats = df.groupby('network_state').agg({
            'jpeg_quality': 'mean',
            'transmission_latency': 'mean',
            'network_rtt': 'mean',
            'packet_loss': 'mean',
            'drone_distance': 'mean'
        }).round(3)
        print(network_stats)
        
        # Drone role analysis
        print(f"\n--- DRONE ROLES ---")
        role_stats = df.groupby('drone_role').agg({
            'jpeg_quality': 'mean',
            'transmission_latency': 'mean',
            'file_size_bytes': 'mean'
        }).round(3)
        print(role_stats)
        
        return comp_stats, network_stats, role_stats
    
    def create_comprehensive_plots(self, df):
        """Create comprehensive visualization dashboard"""
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        
        # Plot 1: Quality distribution by compression type
        sns.boxplot(data=df, x='compression_type', y='jpeg_quality', ax=axes[0,0])
        axes[0,0].set_title('JPEG Quality Distribution\nby Compression Type')
        axes[0,0].set_ylabel('JPEG Quality')
        
        # Plot 2: Latency comparison
        sns.boxplot(data=df, x='compression_type', y='transmission_latency', ax=axes[0,1])
        axes[0,1].set_title('Transmission Latency Comparison')
        axes[0,1].set_ylabel('Latency (seconds)')
        
        # Plot 3: File size comparison
        df['file_size_kb'] = df['file_size_bytes'] / 1024
        sns.boxplot(data=df, x='compression_type', y='file_size_kb', ax=axes[0,2])
        axes[0,2].set_title('File Size Comparison')
        axes[0,2].set_ylabel('File Size (KB)')
        
        # Plot 4: Network RTT vs Distance
        sns.scatterplot(data=df, x='drone_distance', y='network_rtt', 
                       hue='compression_type', alpha=0.6, ax=axes[1,0])
        axes[1,0].set_title('Drone Distance vs Network RTT')
        axes[1,0].set_xlabel('Distance from GCS (m)')
        axes[1,0].set_ylabel('Network RTT (s)')
        
        # Plot 5: Quality adaptation by network state
        sns.boxplot(data=df, x='network_state', y='jpeg_quality', 
                   hue='compression_type', ax=axes[1,1])
        axes[1,1].set_title('Quality Adaptation by Network State')
        axes[1,1].set_xlabel('Network State')
        axes[1,1].set_ylabel('JPEG Quality')
        
        # Plot 6: Packet loss by distance
        sns.scatterplot(data=df, x='drone_distance', y='packet_loss', 
                       hue='compression_type', alpha=0.6, ax=axes[1,2])
        axes[1,2].set_title('Distance vs Packet Loss')
        axes[1,2].set_xlabel('Distance from GCS (m)')
        axes[1,2].set_ylabel('Packet Loss Rate')
        
        plt.tight_layout()
        plt.savefig('fanet_comprehensive_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def perform_statistical_analysis(self, df):
        """Perform statistical significance tests"""
        print(f"\n--- STATISTICAL SIGNIFICANCE TESTS ---")
        
        # Separate adaptive and static data
        adaptive_data = df[df['compression_type'] == 'adaptive']
        static_data = df[df['compression_type'] == 'static']
        
        # T-test for latency
        if len(adaptive_data) > 1 and len(static_data) > 1:
            t_stat, p_value = stats.ttest_ind(adaptive_data['transmission_latency'], 
                                            static_data['transmission_latency'], 
                                            equal_var=False)
            print(f"Latency T-test: t={t_stat:.3f}, p={p_value:.3f}")
            if p_value < 0.05:
                print("  → Statistically significant difference in latency")
        
        # T-test for file size
        t_stat_size, p_value_size = stats.ttest_ind(adaptive_data['file_size_bytes'], 
                                                   static_data['file_size_bytes'], 
                                                   equal_var=False)
        print(f"File Size T-test: t={t_stat_size:.3f}, p={p_value_size:.3f}")
        
        # Quality variability
        adaptive_quality_std = adaptive_data['jpeg_quality'].std()
        static_quality_std = static_data['jpeg_quality'].std()
        print(f"Quality Variability - Adaptive: {adaptive_quality_std:.2f}, Static: {static_quality_std:.2f}")
        
        # Correlation analysis
        if len(adaptive_data) > 1:
            corr_latency_quality = adaptive_data['transmission_latency'].corr(adaptive_data['jpeg_quality'])
            print(f"Adaptive: Latency-Quality Correlation: {corr_latency_quality:.3f}")
    
    def run_analysis(self):
        """Main analysis function"""
        print("Loading combined FANET experiment data...")
        df = self.load_combined_data()
        
        if df is None or df.empty:
            print("No data found for analysis")
            return
        
        # Comprehensive analysis
        comp_stats, network_stats, role_stats = self.analyze_comprehensive_results(df)
        
        # Statistical analysis
        self.perform_statistical_analysis(df)
        
        # Create comprehensive plots
        print("\nGenerating comprehensive visualizations...")
        self.create_comprehensive_plots(df)
        
        # Save detailed results
        df.to_csv('fanet_detailed_analysis.csv', index=False)
        print(f"\nDetailed FANET analysis saved to 'fanet_detailed_analysis.csv'")
        
        # Summary report
        print(f"\n=== KEY FINDINGS ===")
        print(f"• Collected {len(df)} FANET transmissions across multiple network conditions")
        print(f"• {df['compression_type'].value_counts().to_dict()} compression distribution")
        print(f"• Network states observed: {', '.join(df['network_state'].unique())}")
        print(f"• Drone roles: {', '.join(df['drone_role'].unique())}")
        print(f"• Quality range: {df['jpeg_quality'].min()}-{df['jpeg_quality'].max()}")
        print(f"• Distance range: {df['drone_distance'].min():.1f}-{df['drone_distance'].max():.1f} meters")

if __name__ == "__main__":
    analyzer = CombinedResultsAnalyzer()
    analyzer.run_analysis()
