import json
import os
import time
from datetime import datetime
from openai import OpenAI
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend for thread safety
import matplotlib.pyplot as plt
from matplotlib import colors
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas
import concurrent.futures
import threading

from template_double_turns import construct_prompt, parse_output, parse_verification

# Configuration
API_KEY = "sk-fb61f5560c4a475ab2662dcfe34bc7cf"  # REPLACE WITH YOUR DEEPSEEK API KEY
BASE_URL = "https://api.deepseek.com/v1"  # DeepSeek Official Endpoint
MODEL_NAME = "deepseek-chat"  # V3.2 non-reasoning as requested
INPUT_FILE = "val.jsonl"  # Ensure this file exists
OUTPUT_FILE = "results/{strategy_name}_double_turns_result_{timestamp}.json"

# Lock for synchronized printing to avoid interleaved console output
print_lock = threading.Lock()


def load_jsonl(path):
    """Reads the JSONL file."""
    data = []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                data.append(json.loads(line))
    return data


def check_accuracy(prediction, ground_truth):
    """Checks for Exact Match."""
    if not prediction or not ground_truth:
        return 0

    # Check dimensions
    if len(prediction) != len(ground_truth):
        return 0
    if len(prediction[0]) != len(ground_truth[0]):
        return 0

    # Check elements
    for i in range(len(prediction)):
        for j in range(len(prediction[i])):
            if prediction[i][j] != ground_truth[i][j]:
                return 0
    return 1


def speak_and_listen(client, messages, temperature=1.0, retries=3):
    """Calls the Model API and returns content, usage stats, and duration."""
    for attempt in range(retries):
        try:
            start_time = time.time()
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                temperature=temperature,
                max_tokens=8000,
                stream=False
            )
            duration = time.time() - start_time
            
            content = response.choices[0].message.content
            
            # Extract token usage if available
            usage = {
                "input_tokens": 0,
                "output_tokens": 0,
                "total_tokens": 0
            }
            if hasattr(response, 'usage') and response.usage:
                usage["input_tokens"] = response.usage.prompt_tokens
                usage["output_tokens"] = response.usage.completion_tokens
                usage["total_tokens"] = response.usage.total_tokens

            return content, usage, duration
        except Exception as e:
            with print_lock:
                print(f"Attempt {attempt+1} failed: {e}")
            time.sleep(2) # Wait before retry
    return "", {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}, 0


def plot_comparison(pred_grid, truth_grid, filename):
    """
    Plots the Prediction and Ground Truth side-by-side in a single image.
    Thread-safe implementation using Figure object directly.
    """
    # ARC uses 10 colors (0-9)
    cmap = colors.ListedColormap([
        '#000000', '#0074D9', '#FF4136', '#2ECC40', '#FFDC00',
        '#AAAAAA', '#F012BE', '#FF851B', '#7FDBFF', '#870C25'
    ])
    norm = colors.Normalize(vmin=0, vmax=9)

    # Create Figure object explicitly (thread-safe)
    fig = Figure(figsize=(8, 4))
    canvas = FigureCanvas(fig)
    
    # --- Plot Prediction (Left) ---
    ax0 = fig.add_subplot(1, 2, 1)
    if pred_grid and isinstance(pred_grid, list):
        try:
            ax0.imshow(pred_grid, cmap=cmap, norm=norm)
            ax0.set_title("Prediction")
        except Exception:
            ax0.text(0.5, 0.5, "Render Error", ha='center')
    else:
        ax0.text(0.5, 0.5, "Invalid Output", ha='center')
    ax0.axis('off')

    # --- Plot Ground Truth (Right) ---
    ax1 = fig.add_subplot(1, 2, 2)
    ax1.imshow(truth_grid, cmap=cmap, norm=norm)
    ax1.set_title("Ground Truth")
    ax1.axis('off')

    # Final layout adjustments and save
    fig.tight_layout()
    fig.savefig(filename)
    # Figure is garbage collected, no explicit close needed like in pyplot state machine


def process_single_task_double_turn(client, task, i, total, strategy_name, plot_dir):
    """
    Worker function to process a single task with double-turn logic.
    """
    try:
        # 1. Construct Prompt
        messages = construct_prompt(task, strategy=strategy_name)

        # 2. Call API (Turn 1)
        # Adding a small sleep to avoid rate limits if necessary
        # time.sleep(0.5) 
        
        # Log Turn 1
        # with print_lock:
        #    print(f"Task {i+1}: Turn 1 thinking...")
            
        raw_response_1, usage_1, duration_1 = speak_and_listen(client, messages)

        # 3. Verification Logic
        verification_grid = parse_verification(raw_response_1)
        last_train_output = task['train'][-1]['output']
        
        # Check verification accuracy
        ver_score = check_accuracy(verification_grid, last_train_output)
        
        prediction = []
        turn_2_occurred = False
        usage_2 = {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
        duration_2 = 0
        
        if ver_score == 1:
            # Verification Passed: Parse final solution directly
            # with print_lock:
            #    print(f"  Task {i+1} > Verification Passed.")
            prediction = parse_output(raw_response_1)
        else:
            # Verification Failed: Turn 2
            # with print_lock:
            #    print(f"  Task {i+1} > Verification Failed. Attempting Turn 2...")
            turn_2_occurred = True
            
            # Construct Feedback
            feedback_msg = (
                "Your verification step failed. The grid you produced for the Last Training Example was INCORRECT.\n"
                f"Expected Output (Shape {len(last_train_output)}x{len(last_train_output[0])}):\n{last_train_output}\n\n"
                "Please RE-ANALYZE the patterns. Find the mistake in your logic. "
                "Then, strictly output the correct Test Input solution in the ### FINAL SOLUTION ### block."
            )
            
            # Append history
            messages.append({"role": "assistant", "content": raw_response_1})
            messages.append({"role": "user", "content": feedback_msg})
            
            # Call API (Turn 2)
            raw_response_2, usage_2, duration_2 = speak_and_listen(client, messages)
            prediction = parse_output(raw_response_2)

        # 4. Get Ground Truth for Test
        # Note: val.jsonl test field is a list, we take the first output
        ground_truth = task['test'][0]['output']

        # 5. Check Accuracy
        score = check_accuracy(prediction, ground_truth)
        
        # Plotting
        if prediction: 
            try:
                status = "success" if score == 1 else "fail"
                filename = f"{plot_dir}/task_{i}_{status}.png"
                plot_comparison(prediction, ground_truth, filename)
            except Exception as e:
                with print_lock:
                    print(f"Plotting error on task {i}: {e}")

        # Combine metrics
        total_time = duration_1 + duration_2
        total_input_tokens = usage_1["input_tokens"] + usage_2["input_tokens"]
        total_output_tokens = usage_1["output_tokens"] + usage_2["output_tokens"]

        # Log status
        with print_lock:
            status_msg = f"Task {i + 1}/{total}: {'SUCCESS' if score else 'FAIL'} (Time: {total_time:.2f}s, In: {total_input_tokens}, Out: {total_output_tokens})"
            if turn_2_occurred:
                status_msg += " [Turn 2 Used]"
            print(status_msg)

        return {
            "id": i,
            "correct": score,
            "prediction": prediction,
            "verification_passed": ver_score == 1,
            "turn_2_used": turn_2_occurred,
            "time_used": total_time,
            "input_tokens": total_input_tokens,
            "output_tokens": total_output_tokens
        }

    except Exception as e:
        with print_lock:
            print(f"Critical error processing task {i}: {e}")
        return {
            "id": i,
            "correct": 0,
            "prediction": None,
            "verification_passed": False,
            "turn_2_used": False,
            "time_used": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "error": str(e)
        }


def run_evaluation(strategy_name):
    """Runs the full evaluation for a specific strategy using multi-threading."""
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    dataset = load_jsonl(INPUT_FILE)

    total = len(dataset)
    results = []
    
    # Generate timestamp once for consistency between plots and output file
    current_timestamp = datetime.now().timestamp()
    
    plot_dir = f"results/plots/{strategy_name}_double_turns/{current_timestamp}"
    os.makedirs(plot_dir, exist_ok=True)
    
    stats_dir = f"{plot_dir}/statistics"
    os.makedirs(stats_dir, exist_ok=True)

    print(f"\n--- Starting Evaluation: Strategy '{strategy_name}' (Double Turn + Parallel Execution) ---")

    # Use ThreadPoolExecutor to run tasks in parallel
    max_workers = 10  # As requested
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        futures = [
            executor.submit(process_single_task_double_turn, client, task, i, total, strategy_name, plot_dir)
            for i, task in enumerate(dataset)
        ]
        
        # Gather results as they complete (optional, just ensuring we wait for all)
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())

    # Sort results by ID to maintain order in output file/plots
    results.sort(key=lambda x: x['id'])
    
    # Calculate correct count
    correct = sum(r['correct'] for r in results)

    # --- Statistics & Plotting (Main Thread) ---
    if results:
        times = [r["time_used"] for r in results]
        in_tokens = [r["input_tokens"] for r in results]
        out_tokens = [r["output_tokens"] for r in results]
        task_ids = [r["id"] + 1 for r in results]

        avg_time = sum(times) / len(times)
        avg_in = sum(in_tokens) / len(in_tokens)
        avg_out = sum(out_tokens) / len(out_tokens)

        print(f"\n--- Statistics for '{strategy_name}' (Double Turns) ---")
        print(f"Average Time: {avg_time:.2f}s")
        print(f"Average Input Tokens: {avg_in:.1f}")
        print(f"Average Output Tokens: {avg_out:.1f}")

        # Combined Plot: Time and Tokens per Task
        fig, ax1 = plt.subplots(figsize=(12, 6))

        # Plot Time on Primary Y-axis (Left)
        color_time = 'tab:blue'
        ax1.set_xlabel('Task ID')
        ax1.set_ylabel('Time (s)', color=color_time)
        line1, = ax1.plot(task_ids, times, marker='o', linestyle='-', color=color_time, label='Time Used')
        ax1.tick_params(axis='y', labelcolor=color_time)
        ax1.grid(True)

        # Create Secondary Y-axis (Right) for Tokens
        ax2 = ax1.twinx()
        color_in = 'tab:green'
        color_out = 'tab:orange'
        ax2.set_ylabel('Token Count', color='black')
        
        line2, = ax2.plot(task_ids, in_tokens, marker='s', linestyle='--', color=color_in, label='Input Tokens')
        line3, = ax2.plot(task_ids, out_tokens, marker='^', linestyle=':', color=color_out, label='Output Tokens')
        ax2.tick_params(axis='y', labelcolor='black')

        # Combine legends
        lines = [line1, line2, line3]
        labels = [l.get_label() for l in lines]
        ax1.legend(lines, labels, loc='upper left')

        plt.title(f"Time and Token Usage per Task ({strategy_name} - Double Turns)")
        plt.tight_layout()
        plt.savefig(f"{stats_dir}/combined_metrics.png")
        plt.close()

    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    with open(OUTPUT_FILE.format(strategy_name=strategy_name, timestamp=current_timestamp), 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=4)
    
    accuracy = (correct / total) * 100
    print(f"Strategy: {strategy_name} | Accuracy: {accuracy:.2f}% ({correct}/{total})")
    return accuracy, avg_time, avg_in, avg_out


def main():
    # List of strategies to test
    strategies = [
        # "baseline",
        "cot",
        # "role_play",
        # "python_coder",
        # "detailed_guidelines",
        # "analogy"
    ]

    final_report = {}

    for strat in strategies:
        acc, avg_time, avg_in, avg_out = run_evaluation(strat)
        final_report[strat] = {
            "accuracy": acc,
            "avg_time": avg_time,
            "avg_in": avg_in,
            "avg_out": avg_out
        }

    print("\n\n=== Final Comparative Report ===")
    for strat, metrics in final_report.items():
        print(f"{strat:<20}: Acc: {metrics['accuracy']:.2f}% | Time: {metrics['avg_time']:.2f}s | In: {metrics['avg_in']:.1f} | Out: {metrics['avg_out']:.1f}")


if __name__ == "__main__":
    main()
