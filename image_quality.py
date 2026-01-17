# image_quality.py - Simplified version without OpenCV
import numpy as np
from PIL import Image
import os
import math

class ImageQualityAnalyzer:
    def __init__(self, original_dir="original_images", compressed_dir="received"):
        self.original_dir = original_dir
        self.compressed_dir = compressed_dir
        
    def calculate_mse(self, img1, img2):
        """Calculate Mean Squared Error"""
        try:
            # Convert to numpy arrays and ensure same size
            if isinstance(img1, Image.Image):
                img1 = np.array(img1)
            if isinstance(img2, Image.Image):
                img2 = np.array(img2)
                
            # Resize if dimensions don't match
            if img1.shape != img2.shape:
                img2 = np.array(Image.fromarray(img2).resize((img1.shape[1], img1.shape[0])))
                
            return np.mean((img1 - img2) ** 2)
        except Exception as e:
            print(f"Error calculating MSE: {e}")
            return float('inf')
    
    def calculate_psnr(self, original, compressed):
        """Calculate Peak Signal-to-Noise Ratio using MSE"""
        try:
            mse = self.calculate_mse(original, compressed)
            if mse == 0:
                return float('inf')
            max_pixel = 255.0
            return 20 * math.log10(max_pixel / math.sqrt(mse))
        except Exception as e:
            print(f"Error calculating PSNR: {e}")
            return 0
    
    def calculate_ssim_simple(self, original, compressed):
        """Simplified SSIM calculation without scikit-image"""
        try:
            # Convert to grayscale
            if isinstance(original, Image.Image):
                original = np.array(original.convert('L'))
            else:
                if len(original.shape) == 3:
                    original = np.dot(original[...,:3], [0.2989, 0.5870, 0.1140])
                    
            if isinstance(compressed, Image.Image):
                compressed = np.array(compressed.convert('L'))
            else:
                if len(compressed.shape) == 3:
                    compressed = np.dot(compressed[...,:3], [0.2989, 0.5870, 0.1140])
            
            # Resize if dimensions don't match
            if original.shape != compressed.shape:
                compressed = np.array(Image.fromarray(compressed).resize((original.shape[1], original.shape[0])))
            
            # Simple similarity measure (correlation coefficient)
            original_flat = original.flatten()
            compressed_flat = compressed.flatten()
            
            correlation = np.corrcoef(original_flat, compressed_flat)[0,1]
            return max(0, correlation)  # Ensure non-negative
        except Exception as e:
            print(f"Error calculating SSIM: {e}")
            return 0
    
    def calculate_compression_ratio(self, original_path, compressed_path):
        """Calculate compression ratio"""
        try:
            original_size = os.path.getsize(original_path)
            compressed_size = os.path.getsize(compressed_path)
            return original_size / compressed_size if compressed_size > 0 else 0
        except:
            return 0
    
    def analyze_single_image(self, original_path, compressed_path):
        """Analyze quality metrics for a single image pair"""
        try:
            original = Image.open(original_path)
            compressed = Image.open(compressed_path)
            
            psnr_value = self.calculate_psnr(original, compressed)
            ssim_value = self.calculate_ssim_simple(original, compressed)
            compression_ratio = self.calculate_compression_ratio(original_path, compressed_path)
            
            return {
                'psnr': psnr_value,
                'ssim': ssim_value,
                'compression_ratio': compression_ratio,
                'original_size': os.path.getsize(original_path),
                'compressed_size': os.path.getsize(compressed_path),
                'quality_reduction': (1 - (os.path.getsize(compressed_path) / os.path.getsize(original_path))) * 100
            }
        except Exception as e:
            print(f"Error analyzing {compressed_path}: {e}")
            return None
    
    def analyze_experiment_results(self):
        """Analyze all transmitted images"""
        results = []
        
        if not os.path.exists(self.compressed_dir):
            print(f"Compressed images directory '{self.compressed_dir}' not found")
            return results
            
        # Get original test image
        original_image = "test.jpg"
        if not os.path.exists(original_image):
            print(f"Original test image '{original_image}' not found")
            return results
        
        # Analyze each compressed image
        for filename in os.listdir(self.compressed_dir):
            if filename.endswith('.jpg'):
                compressed_path = os.path.join(self.compressed_dir, filename)
                metrics = self.analyze_single_image(original_image, compressed_path)
                
                if metrics:
                    # Extract quality from filename (format: test_qXX_timestamp.jpg)
                    try:
                        quality = int(filename.split('_q')[-1].split('_')[0])
                        metrics['target_quality'] = quality
                        metrics['filename'] = filename
                        results.append(metrics)
                    except:
                        metrics['target_quality'] = 0
                        metrics['filename'] = filename
                        results.append(metrics)
        
        return results
    
    def generate_quality_report(self, results):
        """Generate a quality analysis report"""
        if not results:
            print("No results to analyze")
            return
            
        print("=" * 60)
        print("IMAGE QUALITY ANALYSIS REPORT")
        print("=" * 60)
        
        # Calculate averages
        avg_psnr = np.mean([r['psnr'] for r in results])
        avg_ssim = np.mean([r['ssim'] for r in results])
        avg_compression_ratio = np.mean([r['compression_ratio'] for r in results])
        avg_quality_reduction = np.mean([r['quality_reduction'] for r in results])
        
        print(f"\nOverall Averages:")
        print(f"  PSNR: {avg_psnr:.2f} dB")
        print(f"  SSIM (simplified): {avg_ssim:.3f}")
        print(f"  Compression Ratio: {avg_compression_ratio:.2f}x")
        print(f"  Size Reduction: {avg_quality_reduction:.1f}%")
        
        # Group by quality levels
        quality_groups = {}
        for result in results:
            quality = result['target_quality']
            if quality not in quality_groups:
                quality_groups[quality] = []
            quality_groups[quality].append(result)
        
        print(f"\nQuality Level Analysis:")
        for quality in sorted(quality_groups.keys()):
            group = quality_groups[quality]
            group_psnr = np.mean([r['psnr'] for r in group])
            group_ssim = np.mean([r['ssim'] for r in group])
            group_size = np.mean([r['compressed_size'] for r in group])
            
            print(f"  Q{quality:2d}: PSNR={group_psnr:6.2f} dB, SSIM={group_ssim:.3f}, Size={group_size/1024:6.1f} KB")
    
    def plot_quality_metrics(self, results):
        """Create plots of quality metrics"""
        try:
            import matplotlib.pyplot as plt
            import pandas as pd
            
            df = pd.DataFrame(results)
            
            fig, axes = plt.subplots(2, 2, figsize=(12, 10))
            
            # Plot 1: Quality vs PSNR
            axes[0,0].scatter(df['target_quality'], df['psnr'], alpha=0.6)
            axes[0,0].set_xlabel('JPEG Quality')
            axes[0,0].set_ylabel('PSNR (dB)')
            axes[0,0].set_title('Quality vs PSNR')
            axes[0,0].grid(True, alpha=0.3)
            
            # Plot 2: Quality vs SSIM
            axes[0,1].scatter(df['target_quality'], df['ssim'], alpha=0.6, color='orange')
            axes[0,1].set_xlabel('JPEG Quality')
            axes[0,1].set_ylabel('SSIM (simplified)')
            axes[0,1].set_title('Quality vs SSIM')
            axes[0,1].grid(True, alpha=0.3)
            
            # Plot 3: Quality vs File Size
            axes[1,0].scatter(df['target_quality'], df['compressed_size']/1024, alpha=0.6, color='green')
            axes[1,0].set_xlabel('JPEG Quality')
            axes[1,0].set_ylabel('File Size (KB)')
            axes[1,0].set_title('Quality vs File Size')
            axes[1,0].grid(True, alpha=0.3)
            
            # Plot 4: PSNR vs File Size
            axes[1,1].scatter(df['psnr'], df['compressed_size']/1024, alpha=0.6, color='red')
            axes[1,1].set_xlabel('PSNR (dB)')
            axes[1,1].set_ylabel('File Size (KB)')
            axes[1,1].set_title('PSNR vs File Size')
            axes[1,1].grid(True, alpha=0.3)
            
            plt.tight_layout()
            plt.savefig('quality_analysis.png', dpi=300, bbox_inches='tight')
            plt.show()
            
        except ImportError:
            print("Matplotlib not available for plotting")

def main():
    analyzer = ImageQualityAnalyzer()
    
    print("Analyzing image quality metrics...")
    results = analyzer.analyze_experiment_results()
    
    if results:
        analyzer.generate_quality_report(results)
        analyzer.plot_quality_metrics(results)
        
        # Save detailed results
        import pandas as pd
        df = pd.DataFrame(results)
        df.to_csv('quality_analysis_results.csv', index=False)
        print(f"\nDetailed quality analysis saved to 'quality_analysis_results.csv'")
    else:
        print("No compressed images found for analysis")

if __name__ == "__main__":
    main()
