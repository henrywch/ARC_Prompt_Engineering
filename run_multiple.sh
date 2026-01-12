#!/bin/bash

# Define the number of runs
NUM_RUNS=10
SCRIPT_PATH="test_prompt.py"

echo "Starting experiment loop for $NUM_RUNS runs..."

for ((i=1; i<=NUM_RUNS; i++))
do
    echo "----------------------------------------"
    echo "Running iteration $i of $NUM_RUNS"
    echo "Timestamp: $(date)"
    
    python "$SCRIPT_PATH"
    
    # Check if the python script executed successfully
    if [ $? -eq 0 ]; then
        echo "Iteration $i completed successfully."
    else
        echo "Iteration $i failed. Exiting loop."
        exit 1
    fi
    
    # Optional: sleep briefly between runs to ensure distinct timestamps or cool down
    sleep 2
done

echo "----------------------------------------"
echo "All $NUM_RUNS iterations completed."
