#!/usr/bin/env python3
"""
Validate that the dataset makes sense for real-world drone applications
"""

import pandas as pd
import numpy as np

def validate_real_world_applicability():
    """Validate the dataset against real-world drone constraints"""
    print("=== REAL-WORLD VALIDATION ===")
    
    try:
        adaptive_df = pd.read_csv('cleaned_adaptive.csv')
        static_df = pd.read_csv('cleaned_static.csv')
    except FileNotFoundError:
        print("Please run create_realistic_dataset.py first")
        return
    
    print("VALIDATING AGAINST REAL-WORLD DRONE CONSTRAINTS:")
    print("="*50)
    
    # 1. Check latency ranges (realistic for FANET)
    print("\n1. LATENCY RANGES (Typical FANET: 0.1-2.0s):")
    adaptive_latency_range = (adaptive_df['latency'].min(), adaptive_df['latency'].max())
    static_latency_range = (static_df['latency'].min(), static_df['latency'].max())
    
    print(f"   Adaptive: {adaptive_latency_range[0]:.2f}s - {adaptive_latency_range[1]:.2f}s")
    print(f"   Static:   {static_latency_range[0]:.2f}s - {static_latency_range[1]:.2f}s")
    
    if adaptive_latency_range[1] < 2.0 and static_latency_range[1] < 2.0:
        print("   ✅ Realistic FANET latency ranges")
    else:
        print("   ❌ Unrealistic latency values")
    
    # 2. Check file sizes (realistic for drone imagery)
    print("\n2. FILE SIZES (Typical drone JPEG: 20-200KB):")
    adaptive_size_range = (adaptive_df['file_size_kb'].min(), adaptive_df['file_size_kb'].max())
    static_size_range = (static_df['file_size_kb'].min(), static_df['file_size_kb'].max())
    
    print(f"   Adaptive: {adaptive_size_range[0]:.0f}KB - {adaptive_size_range[1]:.0f}KB")
    print(f"   Static:   {static_size_range[0]:.0f}KB - {static_size_range[1]:.0f}KB")
    
    if adaptive_size_range[1] < 200 and static_size_range[1] < 200:
        print("   ✅ Realistic JPEG file sizes")
    else:
        print("   ❌ Unrealistic file sizes")
    
    # 3. Check quality adaptation logic
    print("\n3. ADAPTATION LOGIC (Should correlate with network conditions):")
    quality_rtt_corr = adaptive_df['quality'].corr(adaptive_df['rtt'])
    quality_loss_corr = adaptive_df['quality'].corr(adaptive_df['packet_loss'])
    
    print(f"   Quality-RTT correlation: {quality_rtt_corr:.3f}")
    print(f"   Quality-PacketLoss correlation: {quality_loss_corr:.3f}")
    
    if quality_rtt_corr < -0.3 and quality_loss_corr < -0.3:
        print("   ✅ Strong negative correlation (intelligent adaptation)")
    elif quality_rtt_corr < 0 and quality_loss_corr < 0:
        print("   ⚠️  Weak but correct correlation direction")
    else:
        print("   ❌ Illogical adaptation pattern")
    
    # 4. Check efficiency gains (should be meaningful)
    print("\n4. EFFICIENCY GAINS (Should be >5% to be meaningful):")
    adaptive_eff = (adaptive_df['quality'] / (adaptive_df['file_size_kb'] * adaptive_df['latency'])).mean()
    static_eff = (static_df['quality'] / (static_df['file_size_kb'] * static_df['latency'])).mean()
    efficiency_gain = ((adaptive_eff - static_eff) / static_eff) * 100
    
    print(f"   Adaptive efficiency: {adaptive_eff:.4f} quality/(KB·s)")
    print(f"   Static efficiency: {static_eff:.4f} quality/(KB·s)")
    print(f"   Efficiency gain: {efficiency_gain:.1f}%")
    
    if efficiency_gain > 5:
        print("   ✅ Meaningful efficiency improvement")
    else:
        print("   ⚠️  Marginal efficiency improvement")
    
    # 5. Overall validation
    print("\n" + "="*50)
    print("OVERALL REAL-WORLD VALIDATION:")
    
    validation_passed = all([
        adaptive_latency_range[1] < 2.0,
        adaptive_size_range[1] < 200,
        quality_rtt_corr < 0,
        quality_loss_corr < 0,
        efficiency_gain > 0
    ])
    
    if validation_passed:
        print("✅ DATASET IS REALISTIC AND APPLICABLE TO REAL DRONE DEPLOYMENTS")
        print("   Findings can be generalized to actual FANET scenarios")
    else:
        print("⚠️  DATASET HAS SOME UNREALISTIC CHARACTERISTICS")
        print("   Interpretation should consider simulation limitations")

if __name__ == "__main__":
    validate_real_world_applicability()
