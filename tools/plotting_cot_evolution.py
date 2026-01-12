import matplotlib.pyplot as plt
import numpy as np
import os

def plot_cot_evolution_ranges():
    """
    Plots the accuracy ranges for the 4 stages of CoT evolution using floating bars.
    """
    
    # Stages
    stages = [
        "1. Baseline",
        "2. Rule Summarized\n(Knowledge Base)",
        "3. Conditioned CoT\n(Simple/Complex)",
        "4. 3D Spatial Abstraction\n(Peak Performance)",
        "5. Double-Turn\n(Verification)"
    ]
    
    # Accuracy Ranges (Min, Max)
    # Baseline: 40 - 46.67
    # Rule Summarized: 30.00 - 33.33
    # Conditioned: 46.67 - 53.33 (As per user's latest correction)
    # 3D Spatial: 40.00 - 56.67 (As per user's latest correction: Peak but high variance)
    # Double-Turn: 46.67 - 53.33 (Stable but lower peak)
    
    mins = [40.00, 30.00, 46.67, 40.00, 46.67]
    maxs = [46.67, 33.33, 53.33, 56.67, 53.33]
    
    # Calculate height (range size) and bottom (min)
    heights = np.array(maxs) - np.array(mins)
    bottoms = np.array(mins)

    x = np.arange(len(stages))
    width = 0.5

    fig, ax = plt.subplots(figsize=(12, 7))

    # Plot bars
    # We use a distinct color for the "Peak" (3D) and "Stable" (Double-Turn)
    colors = ['#cccccc', '#8c564b', '#1f77b4', '#d62728', '#2ca02c'] 
    
    rects = ax.bar(x, heights, width, bottom=bottoms, color=colors, alpha=0.9, edgecolor='black')

    # Formatting
    ax.set_ylabel('Accuracy Range (%)', fontsize=12, fontweight='bold')
    ax.set_title('Evolution of CoT Performance: Stability vs. Peak Accuracy', fontsize=14, fontweight='bold', pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(stages, fontsize=10, rotation=0)
    ax.set_ylim(25, 60)  # Zoom in on the relevant accuracy band
    
    # Add grid lines for easier reading
    ax.yaxis.grid(True, linestyle='--', alpha=0.3)

    # Label ranges
    for i, rect in enumerate(rects):
        height = rect.get_height()
        bottom = rect.get_y()
        top = bottom + height
        
        # Label the Top (Max)
        ax.annotate(f'{maxs[i]:.2f}%',
                    xy=(rect.get_x() + rect.get_width() / 2, top),
                    xytext=(0, 3),  # 3 points vertical offset
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=9, fontweight='bold')
                    
        # Label the Bottom (Min)
        ax.annotate(f'{mins[i]:.2f}%',
                    xy=(rect.get_x() + rect.get_width() / 2, bottom),
                    xytext=(0, -12),  # down offset
                    textcoords="offset points",
                    ha='center', va='top', fontsize=9)

    plt.tight_layout()
    
    # Save
    os.makedirs('results/plots/statistics', exist_ok=True)
    output_path = 'results/plots/statistics/cot_evolution_ranges.png'
    plt.savefig(output_path, dpi=300)
    print(f"Plot saved to {output_path}")
    plt.close()

if __name__ == "__main__":
    plot_cot_evolution_ranges()

