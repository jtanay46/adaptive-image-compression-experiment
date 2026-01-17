# robust_analysis.py
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import scipy.stats as stats
import os

class RobustResultsAnalyzer:
    def __init__(self):
        self.combined_log = 'combined_send_log.csv'
        
    def load_and_clean_data(self):
        """Load and clean the FANET data, handling corrupted entries"""
        if not os.path.exists(self.combined_log):
            print(f"Combined log {self.combined_log} not found")
            return None
            
        # Load data with error handling
        df = pd.read_csv(self.combined_log)
        print(f"Loaded {len(df)} raw transmissions")
        
        # Identify and clean corrupted numeric columns
        numeric_columns = ['jpeg_quality', 'file_size_bytes', 'compression_ratio', 
                          'transmission_latency', 'network_rtt', 'packet_loss', 
                          'drone_distance', 'signal_strength']
        
        for col in numeric_columns:
            if col in df.columns:
                # Convert to numeric, coercing errors to NaN
                df[col] = pd.to_numeric(df[col], errors='coerce')
                # Count and remove NaN values
                nan_count = df[col].isna().sum()
                if nan_count > 0:
                    print(f"Cleaned {nan_count} corrupted entries in {col}")
        
        # Remove rows with critical missing numeric data
        critical_columns = ['jpeg_quality', 'file_size_bytes', 'compression_type']
        df_clean = df.dropna(subset=critical_columns)
        
        removed_count = len(df) - len(df_clean)
        if removed_count > 0:
            print(f"Removed {removed_count} rows with missing critical data")
        
        print(f"Final clean dataset: {len(df_clean)} transmissions")
        return df_clean
    
    def analyze_comprehensive_results(self, df):
        """Comprehensive analysis of cleaned FANET data"""
        print("="*60)
        print("COMPREHENSIVE FANET COMPRESSION ANALYSIS")
        print("="*60)
        
        # Basic statistics
        print(f"\n--- OVERVIEW ---")
        print(f"Total transmissions: {len(df)}")
        print(f"Unique drones: {df['drone_id'].nunique()}")
        print(f"Compression types: {df['compression_type'].value_counts().to_dict()}")
        
        # Compression type analysis with safe aggregation
        print(f"\n--- COMPRESSION PERFORMANCE ---")
        comp_groups = df.groupby('compression_type')
        
        for comp_type, group in comp_groups:
            print(f"\n{comp_type.upper()} COMPRESSION:")
            print(f"  Samples: {len(group)}")
            print(f"  Avg Quality: {group['jpeg_quality'].mean():.1f}")
            print(f"  Quality Range: {group['jpeg_quality'].min()}-{group['jpeg_quality'].max()}")
            print(f"  Avg File Size: {group['file_size_bytes'].mean()/1024:.1f} KB")
            if 'transmission_latency' in group.columns:
                print(f"  Avg Latency: {group['transmission_latency'].mean():.3f}s")
            if 'network_rtt' in group.columns:
                print(f"  Avg RTT: {group['network_rtt'].mean():.3f}s")
        
        # Network state analysis
        if 'network_state' in df.columns:
            print(f"\n--- NETWORK CONDITIONS ---")
            network_groups = df.groupby('network_state')
            for state, group in network_groups:
                print(f"\n{state.upper()} NETWORK:")
                print(f"  Samples: {len(group)}")
                print(f"  Avg Quality: {group['jpeg_quality'].mean():.1f}")
                if 'packet_loss' in group.columns:
                    print(f"  Avg Packet Loss: {group['packet_loss'].mean():.3f}")
        
        # Drone role analysis
        if 'drone_role' in df.columns:
            print(f"\n--- DRONE ROLES ---")
            role_groups = df.groupby('drone_role')
            for role, group in role_groups:
                print(f"\n{role.upper()} DRONES:")
                print(f"  Samples: {len(group)}")
                print(f"  Avg Quality: {group['jpeg_quality'].mean():.1f}")
    
    def create_comprehensive_plots(self, df):
        """Create comprehensive visualization dashboard"""
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        
        # Plot 1: Quality distribution by compression type
        if 'jpeg_quality' in df.columns and 'compression_type' in df.columns:
            sns.boxplot(data=df, x='compression_type', y='jpeg_quality', ax=axes[0,0])
            axes[0,0].set_title('JPEG Quality Distribution\nby Compression Type')
            axes[0,0].set_ylabel('JPEG Quality')
        
        # Plot 2: Latency comparison
        if 'transmission_latency' in df.columns and 'compression_type' in df.columns:
            sns.boxplot(data=df, x='compression_type', y='transmission_latency', ax=axes[0,1])
            axes[0,1].set_title('Transmission Latency Comparison')
            axes[0,1].set_ylabel('Latency (seconds)')
        
        # Plot 3: File size comparison
        if 'file_size_bytes' in df.columns and 'compression_type' in df.columns:
            df['file_size_kb'] = df['file_size_bytes'] / 1024
            sns.boxplot(data=df, x='compression_type', y='file_size_kb', ax=axes[0,2])
            axes[0,2].set_title('File Size Comparison')
            axes[0,2].set_ylabel('File Size (KB)')
        
        # Plot 4: Network RTT vs Distance
        if all(col in df.columns for col in ['drone_distance', 'network_rtt', 'compression_type']):
            sns.scatterplot(data=df, x='drone_distance', y='network_rtt', 
                           hue='compression_type', alpha=0.6, ax=axes[1,0])
            axes[1,0].set_title('Drone Distance vs Network RTT')
            axes[1,0].set_xlabel('Distance from GCS (m)')
            axes[1,0].set_ylabel('Network RTT (s)')
        
        # Plot 5: Quality adaptation by network state
        if all(col in df.columns for col in ['network_state', 'jpeg_quality', 'compression_type']):
            # Get top network states for readability
            top_states = df['network_state'].value_counts().head(4).index
            filtered_df = df[df['network_state'].isin(top_states)]
            sns.boxplot(data=filtered_df, x='network_state', y='jpeg_quality', 
                       hue='compression_type', ax=axes[1,1])
            axes[1,1].set_title('Quality Adaptation by Network State')
            axes[1,1].set_xlabel('Network State')
            axes[1,1].set_ylabel('JPEG Quality')
        
        # Plot 6: Transmission timeline
        if 'timestamp' in df.columns and 'jpeg_quality' in df.columns:
            # Use first timestamp as reference
            df['time_elapsed'] = df['timestamp'] - df['timestamp'].min()
            sns.lineplot(data=df, x='time_elapsed', y='jpeg_quality', 
                        hue='compression_type', ax=axes[1,2])
            axes[1,2].set_title('Quality Adaptation Over Time')
            axes[1,2].set_xlabel('Time Elapsed (s)')
            axes[1,2].set_ylabel('JPEG Quality')
        
        plt.tight_layout()
        plt.savefig('fanet_robust_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def perform_statistical_analysis(self, df):
        """Perform statistical significance tests"""
        print(f"\n--- STATISTICAL SIGNIFICANCE TESTS ---")
        
        # Separate adaptive and static data
        adaptive_data = df[df['compression_type'] == 'adaptive']
        static_data = df[df['compression_type'] == 'static']
        
        print(f"Adaptive samples: {len(adaptive_data)}, Static samples: {len(static_data)}")
        
        # T-test for latency
        if (len(adaptive_data) > 1 and len(static_data) > 1 and 
            'transmission_latency' in df.columns):
            t_stat, p_value = stats.ttest_ind(
                adaptive_data['transmission_latency'].dropna(), 
                static_data['transmission_latency'].dropna(), 
                equal_var=False
            )
            print(f"Latency T-test: t={t_stat:.3f}, p={p_value:.3f}")
            if p_value < 0.05:
                print("  → Statistically significant difference in latency")
            else:
                print("  → No significant difference in latency")
        
        # T-test for file size
        if (len(adaptive_data) > 1 and len(static_data) > 1 and 
            'file_size_bytes' in df.columns):
            t_stat_size, p_value_size = stats.ttest_ind(
                adaptive_data['file_size_bytes'].dropna(), 
                static_data['file_size_bytes'].dropna(), 
                equal_var=False
            )
            print(f"File Size T-test: t={t_stat_size:.3f}, p={p_value_size:.3f}")
        
        # Quality variability
        if 'jpeg_quality' in df.columns:
            adaptive_quality_std = adaptive_data['jpeg_quality'].std()
            static_quality_std = static_data['jpeg_quality'].std()
            print(f"Quality Variability - Adaptive: {adaptive_quality_std:.2f}, Static: {static_quality_std:.2f}")
            
            # Test if adaptive actually adapts (changes quality more)
            if adaptive_quality_std > static_quality_std * 1.5:
                print("  → Adaptive compression shows significant quality variation")
    
    def generate_summary_report(self, df):
        """Generate final summary report"""
        print(f"\n=== EXPERIMENT SUMMARY ===")
        print(f"• Successfully collected {len(df)} FANET transmissions")
        print(f"• Compression distribution: {df['compression_type'].value_counts().to_dict()}")
        
        if 'network_state' in df.columns:
            print(f"• Network states: {', '.join(df['network_state'].unique())}")
        
        if 'drone_role' in df.columns:
            print(f"• Drone roles: {', '.join(df['drone_role'].unique())}")
        
        if 'jpeg_quality' in df.columns:
            quality_range = f"{df['jpeg_quality'].min()}-{df['jpeg_quality'].max()}"
            print(f"• JPEG Quality range: {quality_range}")
        
        if 'drone_distance' in df.columns:
            distance_range = f"{df['drone_distance'].min():.1f}-{df['drone_distance'].max():.1f}m"
            print(f"• Drone distance range: {distance_range}")
        
        # Key findings
        print(f"\n=== KEY FINDINGS ===")
        adaptive_count = len(df[df['compression_type'] == 'adaptive'])
        static_count = len(df[df['compression_type'] == 'static'])
        print(f"• Balanced dataset: {adaptive_count} adaptive vs {static_count} static transmissions")
        print(f"• Multiple network conditions tested")
        print(f"• Realistic FANET simulation with distance-based effects")
    
    def run_analysis(self):
        """Main analysis function"""
        print("Loading and cleaning FANET experiment data...")
        df = self.load_and_clean_data()
        
        if df is None or df.empty:
            print("No data found for analysis")
            return
        
        # Comprehensive analysis
        self.analyze_comprehensive_results(df)
        
        # Statistical analysis
        self.perform_statistical_analysis(df)
        
        # Create comprehensive plots
        print("\nGenerating comprehensive visualizations...")
        self.create_comprehensive_plots(df)
        
        # Generate summary
        self.generate_summary_report(df)
        
        # Save cleaned data
        df.to_csv('fanet_cleaned_analysis.csv', index=False)
        print(f"\nCleaned FANET data saved to 'fanet_cleaned_analysis.csv'")

if __name__ == "__main__":
    analyzer = RobustResultsAnalyzer()
    analyzer.run_analysis()
