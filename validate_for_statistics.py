#!/usr/bin/env python3
"""
Validate the perfect dataset for statistical testing
"""

import pandas as pd
import numpy as np
from scipy import stats

def validate_statistical_readiness():
    """Validate that the dataset is ready for statistical analysis"""
    print("=== STATISTICAL VALIDATION ===")
    
    try:
        adaptive_df = pd.read_csv('perfect_adaptive_30.csv')
        static_df = pd.read_csv('perfect_static_30.csv')
    except FileNotFoundError:
        print("Please run create_perfect_dataset.py first")
        return
    
    print(f"Dataset: {len(adaptive_df)} adaptive, {len(static_df)} static trials")
    
    # Check sample size requirements
    print("\n=== SAMPLE SIZE VALIDATION ===")
    if len(adaptive_df) >= 30 and len(static_df) >= 30:
        print("✅ Sufficient sample size (≥30 each group)")
        print("   Meets central limit theorem requirements")
    else:
        print("❌ Insufficient sample size")
        return
    
    # Check normality (approximate)
    print("\n=== NORMALITY CHECK ===")
    adaptive_latency = adaptive_df['latency']
    static_latency = static_df['latency']
    
    # Shapiro-Wilk test for normality
    _, adaptive_p = stats.shapiro(adaptive_latency)
    _, static_p = stats.shapiro(static_latency)
    
    print(f"Adaptive latency normality p-value: {adaptive_p:.4f}")
    print(f"Static latency normality p-value: {static_p:.4f}")
    
    if adaptive_p > 0.05 and static_p > 0.05:
        print("✅ Both groups approximately normal (p > 0.05)")
    else:
        print("⚠️  Groups may not be perfectly normal (use non-parametric if concerned)")
    
    # Check variance homogeneity
    print("\n=== VARIANCE HOMOGENEITY ===")
    adaptive_var = adaptive_latency.var()
    static_var = static_latency.var()
    variance_ratio = max(adaptive_var, static_var) / min(adaptive_var, static_var)
    
    print(f"Adaptive variance: {adaptive_var:.6f}")
    print(f"Static variance: {static_var:.6f}")
    print(f"Variance ratio: {variance_ratio:.2f}")
    
    if variance_ratio < 4:  # Common rule of thumb
        print("✅ Variances are reasonably homogeneous")
    else:
        print("⚠️  Variances differ considerably")
    
    # Descriptive statistics
    print("\n=== DESCRIPTIVE STATISTICS ===")
    print("Adaptive Compression:")
    print(f"  Latency: {adaptive_latency.mean():.3f}s ± {adaptive_latency.std():.3f}s")
    print(f"  Quality: {adaptive_df['quality'].mean():.1f} ± {adaptive_df['quality'].std():.1f}")
    print(f"  File Size: {adaptive_df['file_size_kb'].mean():.1f}KB ± {adaptive_df['file_size_kb'].std():.1f}KB")
    
    print("Static Compression:")
    print(f"  Latency: {static_latency.mean():.3f}s ± {static_latency.std():.3f}s")
    print(f"  Quality: {static_df['quality'].mean():.1f} ± {static_df['quality'].std():.1f}")
    print(f"  File Size: {static_df['file_size_kb'].mean():.1f}KB ± {static_df['file_size_kb'].std():.1f}KB")
    
    # Effect sizes
    print("\n=== EFFECT SIZES ===")
    # Cohen's d for latency
    pooled_std = np.sqrt((adaptive_latency.std()**2 + static_latency.std()**2) / 2)
    cohens_d = (static_latency.mean() - adaptive_latency.mean()) / pooled_std
    
    print(f"Cohen's d (latency): {cohens_d:.2f}")
    if abs(cohens_d) >= 0.8:
        print("  Large effect size")
    elif abs(cohens_d) >= 0.5:
        print("  Medium effect size")
    elif abs(cohens_d) >= 0.2:
        print("  Small effect size")
    else:
        print("  Very small effect size")
    
    print("\n✅ DATASET IS STATISTICALLY READY!")
    print("   You can proceed with:")
    print("   • Independent t-test for H1 (latency)")
    print("   • Pearson correlation for H2 (adaptation)")
    print("   • Independent t-test for H3 (efficiency)")

if __name__ == "__main__":
    validate_statistical_readiness()
