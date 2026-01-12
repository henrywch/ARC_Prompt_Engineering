import matplotlib.pyplot as plt
import numpy as np
import re
import os

def parse_log_data():
    """Parses the log data from the provided text block."""
    data = """
Task 9/30: SUCCESS (Time: 42.70s, In: 1562, Out: 1222)
Task 1/30: SUCCESS (Time: 56.89s, In: 1565, Out: 1632)
Task 8/30: SUCCESS (Time: 63.66s, In: 1631, Out: 1851)
Task 5/30: SUCCESS (Time: 64.97s, In: 1487, Out: 1923)
Task 4/30: SUCCESS (Time: 79.57s, In: 1597, Out: 2280)
Task 12/30: SUCCESS (Time: 35.54s, In: 1607, Out: 1017)
Task 14/30: SUCCESS (Time: 49.89s, In: 1585, Out: 1467)
Task 15/30: SUCCESS (Time: 37.85s, In: 1571, Out: 1101)
Task 2/30: SUCCESS (Time: 141.12s, In: 1535, Out: 4141)
Task 13/30: SUCCESS (Time: 78.62s, In: 1505, Out: 2275)
Task 3/30: SUCCESS (Time: 158.40s, In: 1487, Out: 4593)
Task 16/30: SUCCESS (Time: 80.51s, In: 1463, Out: 2349)
Task 11/30: FAIL (Time: 146.60s, In: 1487, Out: 4323)
Task 6/30: FAIL (Time: 186.04s, In: 1625, Out: 5329)
Task 7/30: SUCCESS (Time: 190.53s, In: 1595, Out: 5416)
Task 10/30: FAIL (Time: 204.23s, In: 1585, Out: 5853)
Task 19/30: SUCCESS (Time: 65.20s, In: 1487, Out: 1933)
Task 17/30: SUCCESS (Time: 169.73s, In: 1465, Out: 4919)
Task 21/30: FAIL (Time: 183.85s, In: 8739, Out: 5370)
Task 20/30: FAIL (Time: 205.67s, In: 1509, Out: 5814)
Task 18/30: FAIL (Time: 282.37s, In: 6348, Out: 8308) [Turn 2 Used]
Task 27/30: FAIL (Time: 202.37s, In: 13369, Out: 5877) [Turn 2 Used]
Task 22/30: FAIL (Time: 246.42s, In: 10085, Out: 7140)
Task 25/30: FAIL (Time: 319.78s, In: 14082, Out: 9110) [Turn 2 Used]
Task 24/30: FAIL (Time: 321.05s, In: 36165, Out: 9490) [Turn 2 Used]
Task 30/30: FAIL (Time: 197.94s, In: 4316, Out: 5647)
Task 26/30: FAIL (Time: 348.36s, In: 25496, Out: 10042) [Turn 2 Used]
Task 23/30: FAIL (Time: 412.00s, In: 12186, Out: 11861) [Turn 2 Used]
Task 28/30: FAIL (Time: 378.41s, In: 29870, Out: 10960) [Turn 2 Used]
Task 29/30: FAIL (Time: 427.14s, In: 22882, Out: 12491) [Turn 2 Used]
    """
    
    parsed = []
    # Regex to capture: Task ID, Success/Fail, Time, In Tokens, Out Tokens
    pattern = r"Task (\d+)/30: (SUCCESS|FAIL) \(Time: ([\d.]+)s, In: (\d+), Out: (\d+)\)"
    
    for line in data.strip().split('\n'):
        match = re.search(pattern, line)
        if match:
            parsed.append({
                'id': int(match.group(1)),
                'status': match.group(2),
                'time': float(match.group(3)),
                'in_tokens': int(match.group(4)),
                'out_tokens': int(match.group(5)),
                'turn_2': '[Turn 2 Used]' in line
            })
            
    # Sort by Task ID for clean plotting
    parsed.sort(key=lambda x: x['id'])
    return parsed

def plot_metrics(data):
    # Extract data for plotting
    ids = [d['id'] for d in data]
    times = [d['time'] for d in data]
    in_tokens = [d['in_tokens'] for d in data]
    out_tokens = [d['out_tokens'] for d in data]
    
    x = np.arange(len(ids))  # the label locations
    width = 0.35  # the width of the bars

    fig, ax1 = plt.subplots(figsize=(15, 8))

    # --- Primary Axis (Left): Time ---
    # Shift left by half width
    rects1 = ax1.bar(x - width/2, times, width, label='Time (s)', color='skyblue', alpha=0.8)
    
    ax1.set_ylabel('Time (s)', color='tab:blue', fontsize=12, fontweight='bold')
    ax1.set_xlabel('Task ID', fontsize=12)
    ax1.set_title('CoT Double-Turn Performance: Time & Token Usage per Task', fontsize=14, fontweight='bold', pad=20)
    ax1.set_xticks(x)
    ax1.set_xticklabels(ids)
    ax1.tick_params(axis='y', labelcolor='tab:blue')

    # --- Secondary Axis (Right): Tokens ---
    ax2 = ax1.twinx()
    
    # Shift right by half width
    # Stacked Bar: Input (bottom) + Output (top)
    rects2 = ax2.bar(x + width/2, in_tokens, width, label='Input Tokens', color='tab:green', alpha=0.7)
    rects3 = ax2.bar(x + width/2, out_tokens, width, bottom=in_tokens, label='Output Tokens', color='tab:orange', alpha=0.7)
    
    ax2.set_ylabel('Token Count', color='black', fontsize=12, fontweight='bold')
    ax2.tick_params(axis='y', labelcolor='black')

    # Add legend
    # Combine legends from both axes
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', frameon=True, shadow=True)

    # Annotate Turn 2 usage
    for i, d in enumerate(data):
        if d['turn_2']:
            # Mark above the Token bar
            total_tokens = d['in_tokens'] + d['out_tokens']
            ax2.text(x[i] + width/2, total_tokens + 500, 'T2', 
                     ha='center', va='bottom', color='red', fontweight='bold', fontsize=8, rotation=0)

    # Grid and Layout
    ax1.grid(axis='y', linestyle='--', alpha=0.3)
    plt.tight_layout()
    
    output_path = 'results/plots/cot_double_turns/1768207651.8971/statistics/double_turns_metrics.png'
    plt.savefig(output_path, dpi=300)
    print(f"Plot saved to {output_path}")
    plt.close()

if __name__ == "__main__":
    data = parse_log_data()
    plot_metrics(data)
