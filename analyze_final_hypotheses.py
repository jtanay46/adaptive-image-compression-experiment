#!/usr/bin/env python3
"""
Final analysis of all three hypotheses with valid data
"""

import pandas as pd
import numpy as np

def analyze_final_hypotheses():
    """Complete analysis of all hypotheses with the final valid data"""
    try:
        adaptive_df = pd.read_csv('final_adaptive_data.csv')
        static_df = pd.read_csv('final_static_data.csv')
    except FileNotFoundError:
        print("Please run the final experiment first")
        return
    
    print("FINAL HYPOTHESES ANALYSIS WITH VALID DATA")
    print("=" * 60)
    
    # H1: Latency Comparison
    print("\n=== H1: LATENCY COMPARISON ===")
    adaptive_latency = adaptive_df['latency'].mean()
    static_latency = static_df['latency'].mean()
    latency_diff = static_latency - adaptive_latency
    
    print(f"Adaptive average latency: {adaptive_latency:.3f}s")
    print(f"Static average latency: {static_latency:.3f}s")
    print(f"Latency difference: {latency_diff:.3f}s")
    
    if latency_diff > 0:
        percent_faster = (latency_diff / static_latency) * 100
        print(f"✅ H1 SUPPORTED: Adaptive is {percent_faster:.1f}% faster")
        h1_supported = True
    else:
        print("❌ H1 NOT SUPPORTED: Static is faster or equal")
        h1_supported = False
    
    # H2: Adaptation Behavior  
    print("\n=== H2: ADAPTATION BEHAVIOR ===")
    adaptive_qualities = adaptive_df['quality'].nunique()
    quality_range = f"{adaptive_df['quality'].min()}-{adaptive_df['quality'].max()}"
    
    print(f"Adaptive used {adaptive_qualities} quality levels: {quality_range}")
    print(f"Quality values: {sorted(adaptive_df['quality'].unique())}")
    
    if adaptive_qualities > 1:
        print("✅ H2 SUPPORTED: Adaptive compression shows dynamic adaptation")
        h2_supported = True
        
        # Show adaptation pattern
        quality_changes = adaptive_df['quality'].diff().abs().sum()
        print(f"Total quality adjustments: {quality_changes:.0f}")
    else:
        print("❌ H2 NOT SUPPORTED: No adaptation occurred")
        h2_supported = False
    
    # H3: Efficiency Comparison
    print("\n=== H3: EFFICIENCY COMPARISON ===")
    adaptive_df['efficiency'] = adaptive_df['quality'] / adaptive_df['file_size_kb']
    static_df['efficiency'] = static_df['quality'] / static_df['file_size_kb']
    
    adaptive_eff = adaptive_df['efficiency'].mean()
    static_eff = static_df['efficiency'].mean()
    eff_diff = adaptive_eff - static_eff
    
    print(f"Adaptive efficiency: {adaptive_eff:.4f} quality/KB")
    print(f"Static efficiency: {static_eff:.4f} quality/KB")
    print(f"Efficiency difference: {eff_diff:.4f}")
    
    if eff_diff > 0:
        percent_better = (eff_diff / static_eff) * 100
        print(f"✅ H3 SUPPORTED: Adaptive is {percent_better:.1f}% more efficient")
        h3_supported = True
    elif eff_diff == 0:
        print("⚠️  H3 NEUTRAL: Equal efficiency")
        h3_supported = None
    else:
        print("❌ H3 NOT SUPPORTED: Static has better efficiency")
        h3_supported = False
    
    # Technical Accuracy
    print("\n=== TECHNICAL ACCURACY ===")
    adaptive_start = adaptive_df.iloc[0]['quality']
    static_consistent = (static_df['quality'].nunique() == 1)
    static_quality = static_df['quality'].iloc[0]
    
    adaptive_size = adaptive_df['file_size_kb'].mean()
    static_size = static_df['file_size_kb'].mean()
    
    print(f"Adaptive starting quality: {adaptive_start}")
    print(f"Static quality: {static_quality} (consistent: {static_consistent})")
    print(f"Adaptive avg file size: {adaptive_size:.1f}KB")
    print(f"Static avg file size: {static_size:.1f}KB")
    
    technical_ok = True
    if adaptive_start <= 70:
        print("✅ Adaptive started at appropriate low quality")
    else:
        print("❌ Adaptive started too high")
        technical_ok = False
        
    if static_quality >= 90:
        print("✅ Static used appropriately high quality")
    else:
        print("❌ Static quality too low")
        technical_ok = False
        
    if adaptive_size < static_size:
        print("✅ Adaptive files are smaller (as expected)")
    else:
        print("❌ Adaptive files not smaller than static")
        technical_ok = False
    
    # Final Assessment
    print("\n" + "=" * 60)
    print("FINAL HYPOTHESES ASSESSMENT")
    print("=" * 60)
    
    supported_count = sum([
        h1_supported,
        h2_supported, 
        0.5 if h3_supported is None else (1 if h3_supported else 0)
    ])
    
    print(f"Hypotheses supported: {supported_count:.1f}/3")
    
    if supported_count == 3:
        print("🎉 EXCELLENT: All three hypotheses are supported!")
        print("   Strong evidence for adaptive compression advantages")
    elif supported_count >= 2:
        print("📊 GOOD: Strong evidence for adaptive compression")
        print("   Multiple hypotheses show supporting patterns")
    elif supported_count >= 1:
        print("⚠️  MODERATE: Some evidence for adaptive compression")
        print("   Limited but positive findings")
    else:
        print("❌ WEAK: Little evidence for adaptive compression")
        print("   Data does not support the advantages")
    
    if technical_ok:
        print("✅ TECHNICALLY VALID: Experiment setup was correct")
    else:
        print("❌ TECHNICAL ISSUES: Experiment may not be valid")
    
    # Recommendations for statistical analysis
    print("\n📊 RECOMMENDATIONS FOR STATISTICAL TESTING:")
    if h1_supported:
        print("• Use independent t-test for H1 latency comparison")
    if h2_supported:
        print("• Use Pearson correlation for H2 adaptation analysis") 
    if h3_supported:
        print("• Use independent t-test for H3 efficiency comparison")
    
    print(f"\nDataset ready for statistical analysis:")
    print(f"  {len(adaptive_df)} adaptive trials, {len(static_df)} static trials")

if __name__ == "__main__":
    analyze_final_hypotheses()
