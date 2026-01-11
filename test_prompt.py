import json
import os
import time
from datetime import datetime
from openai import OpenAI
import matplotlib.pyplot as plt
from matplotlib import colors

from template import construct_prompt, parse_output

# Configuration
API_KEY = "L4G6YnPuCiAzsJDyNhDhdrtkVUj2oBP2hUtt9kkde9Q="  # REPLACE WITH YOUR DEEPSEEK API KEY
BASE_URL = "https://cjekjqg5pcqqcghkjb9gegboopdcdpmc.openapi-qb-ai.sii.edu.cn/v1"  # DeepSeek Official Endpoint
MODEL_NAME = "DeepSeek-V3.2-Exp"  # V3.2 non-reasoning as requested
INPUT_FILE = "val.jsonl"  # Ensure this file exists
OUTPUT_FILE = "results/{strategy_name}_result.json"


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
    """Calls the Model API."""
    for attempt in range(retries):
        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                temperature=temperature,
                max_tokens=8000,
                stream=False
            )
            answer = response.choices[0].message.content
            # print(answer)
            
            return response.choices[0].message.content
        except Exception as e:
            print(f"Attempt {attempt+1} failed: {e}")
            time.sleep(2) # Wait before retry

def plot_comparison(pred_grid, truth_grid, filename):
    """
    Plots the Prediction and Ground Truth side-by-side in a single image.
    """
    # ARC uses 10 colors (0-9)
    cmap = colors.ListedColormap([
        '#000000', '#0074D9', '#FF4136', '#2ECC40', '#FFDC00',
        '#AAAAAA', '#F012BE', '#FF851B', '#7FDBFF', '#870C25'
    ])
    norm = colors.Normalize(vmin=0, vmax=9)

    # Create a figure with 2 subplots (1 row, 2 columns)
    fig, axes = plt.subplots(1, 2, figsize=(8, 4))
    
    # --- Plot Prediction (Left) ---
    if pred_grid and isinstance(pred_grid, list):
        try:
            axes[0].imshow(pred_grid, cmap=cmap, norm=norm)
            axes[0].set_title("Prediction")
        except Exception:
            axes[0].text(0.5, 0.5, "Render Error", ha='center')
    else:
        axes[0].text(0.5, 0.5, "Invalid Output", ha='center')
    axes[0].axis('off')

    # --- Plot Ground Truth (Right) ---
    axes[1].imshow(truth_grid, cmap=cmap, norm=norm)
    axes[1].set_title("Ground Truth")
    axes[1].axis('off')

    # Final layout adjustments and save
    plt.tight_layout()
    plt.savefig(filename)
    plt.close()

def run_evaluation(strategy_name):
    """Runs the full evaluation for a specific strategy."""
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    dataset = load_jsonl(INPUT_FILE)

    total = len(dataset)
    correct = 0
    results = []
    
    plot_dir = f"results/plots/{strategy_name}"
    os.makedirs(plot_dir, exist_ok=True)

    print(f"\n--- Starting Evaluation: Strategy '{strategy_name}' ---")

    for i, task in enumerate(dataset):
        # 1. Construct Prompt
        messages = construct_prompt(task, strategy=strategy_name)

        # 2. Call API
        # Adding a small sleep to avoid rate limits if necessary
        # time.sleep(0.5) 
        raw_response = speak_and_listen(client, messages)

        # 3. Parse Output
        prediction = parse_output(raw_response)

        # 4. Get Ground Truth
        # Note: val.jsonl test field is a list, we take the first output
        ground_truth = task['test'][0]['output']

        # 5. Check Accuracy
        score = check_accuracy(prediction, ground_truth)
        correct += score
        
        if prediction: 
            try:
                status = "success" if score == 1 else "fail"
                filename = f"{plot_dir}/task_{i}_{status}.png"
                
                plot_comparison(prediction, ground_truth, filename)
                
            except Exception as e:
                print(f"Plotting error on task {i}: {e}")

        results.append({
            "id": i,
            "correct": score,
            "prediction": prediction
        })
        
        os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
        with open(OUTPUT_FILE.format(strategy_name=strategy_name), 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=4)

        print(f"Task {i + 1}/{total}: {'SUCCESS' if score else 'FAIL'}")

    accuracy = (correct / total) * 100
    print(f"Strategy: {strategy_name} | Accuracy: {accuracy:.2f}% ({correct}/{total})")
    return accuracy


def main():
    if "sk-" in API_KEY:
        print("Please set your API Key in test_prompy.py")
        return

    # List of strategies to test
    strategies = [
        "baseline",
        "cot",
        # "role_play",
        # "python_coder",
        # "detailed_guidelines",
        # "analogy"
    ]

    final_report = {}

    for strat in strategies:
        acc = run_evaluation(strat)
        final_report[strat] = acc

    print("\n\n=== Final Comparative Report ===")
    for strat, acc in final_report.items():
        print(f"{strat:<20}: {acc:.2f}%")


if __name__ == "__main__":
    main()