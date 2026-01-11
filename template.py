import json
import re
import ast


def grid_to_str(grid):
    """Helper to convert a 2D list grid to a clean string representation."""
    rows = len(grid)
    cols = len(grid[0])
    s = f"Shape: ({rows}x{cols})\nGrid:\n"
    s += "[\n" + ",\n".join(f"  {row}" for row in grid) + "\n]"
    return s


def construct_prompt(d, strategy="baseline"):
    """
    Constructs the prompt for the LLM based on the specific strategy.

    Args:
        d (dict): The ARC task data containing 'train' and 'test'.
        strategy (str): The name of the prompt strategy to use.
                        Options: 'baseline', 'cot', 'role_play', 'python_coder',
                                 'analogy', 'detailed_guidelines'.

    Returns:
        list: A list of message dictionaries for the API.
    """

    # 1. Format Training Examples
    train_str = ""
    for idx, example in enumerate(d['train']):
        train_str += f"Example {idx + 1}:\nInput:\n{grid_to_str(example['input'])}\nOutput:\n{grid_to_str(example['output'])}\n\n"

    # 2. Format Test Input
    # Note: d['test'] is a list, but usually contains only 1 item in evaluation context.
    test_input_grid = d['test'][0]['input']
    test_input_str = f"Test Input:\n{grid_to_str(test_input_grid)}\n"

    # --- Strategy Definitions ---

    # Strategy 1: Baseline (Direct Few-Shot)
    if strategy == "baseline":
        system_content = "You are a pattern recognition engine. Your task is to analyze input-output pairs and predict the output for a test input. You must output the result strictly as a raw 2D array."
        user_content = (
            f"{train_str}"
            f"Based on the examples above, solve the following Test Input:\n{test_input_str}\n"
            "Output Requirement:\n"
            "Return ONLY the final output grid inside a JSON code block.\n"
            "Example format:\n"
            "```json\n"
            "[[1, 0], [0, 1]]\n"
            "```"
        )

    # Strategy 2: Chain of Thought (CoT)
    elif strategy == "cot":
        system_content = (
            "You are an expert logic puzzle solver specializing in the Abstraction and Reasoning Corpus (ARC). "
            "Your task is to analyze input-output grid pairs, deduce the underlying transformation rule, and apply it to a test input. "
            "The transformation will always fall into one of these core categories:\n\n"
            "1. GEOMETRY: Rotation, Reflection (Mirroring), Transpose, Rescaling, Cropping.\n"
            "2. EXPANSION & FILL: Pattern Repetition, Flood Fill, Texture Fill, Diagonal Propagation, Ray Casting/Extension, Pixel Expansion.\n"
            "3. DYNAMICS: Gravity (falling), Translation (shifting), Attraction/Magnetism (moving towards targets).\n"
            "4. LOGIC & ARITHMETIC: Boolean ops (XOR/AND), Difference Finding, Color Inversion/Mapping, Conditional Replacement, Denoising, Odd One Out.\n"
            "5. ABSTRACTION: Histograms, Pathfinding, Object Summarization/Mapping.\n\n"
            "You must analyze the pattern step-by-step before answering."
        )
        user_content = (
            f"{train_str}"
            f"Test Input:\n{test_input_str}\n\n"
            "Instructions:\n"
            "1. Analyze the relationship between Input and Output in the examples. HYPOTHESIZE which category the rule belongs to.\n"
            "2. Explicitly state the logic or rule you discovered. Be specific about colors, directions, and conditions.\n"
            "3. Apply this rule to the Test Input step-by-step.\n"
            "4. IMPORTANT: Conclude your response by providing the final output grid inside a JSON code block like this:\n"
            "```json\n"
            "[[...], [...]]\n"
            "```"
        )

    # Strategy 3: Role Play (The Professor)
    elif strategy == "role_play":
        system_content = "You are a distinguished Professor of Abstract Reasoning. You are precise, strict, and formal. You demand answers be formatted exactly as requested."
        user_content = (
            f"Reference Cases:\n{train_str}\n"
            f"Examination Question:\n{test_input_str}\n"
            "Determine the hidden transformation rule. Present your final answer as a Python list of lists.\n"
            "You must encapsulate your final answer within a code block for grading purposes:\n"
            "```python\n"
            "[[row1], [row2], ...]\n"
            "```"
        )

    # Strategy 4: Python Coder (Programmatic Thinking)
    elif strategy == "python_coder":
        system_content = "You are an expert Python Algorithmist. You solve grid problems by mentally simulating a Python transformation function."
        user_content = (
            f"Training Data:\n{train_str}\n"
            f"Target Input:\n{test_input_str}\n"
            "1. Design a mental algorithm to transform input to output.\n"
            "2. Execute this algorithm on the Target Input.\n"
            "3. Print the resulting 2D list inside a Python code block.\n"
            "```python\n"
            "# Your result here\n"
            "[[...], [...]]\n"
            "```"
        )

    # Strategy 5: Detailed Guidelines (Constraint focused)
    elif strategy == "detailed_guidelines":
        system_content = "You are an ARC Solver. You operate under strict formatting constraints. The output must be a valid 2D integer array representing the grid."
        user_content = (
            f"Examples:\n{train_str}\n"
            f"Task:\n{test_input_str}\n"
            "Constraints:\n"
            "- Use integers 0-9 only.\n"
            "- The output dimensions must strictly follow the discovered logic.\n"
            "- Your response must contain a code block containing the resulting list.\n"
            "Format:\n"
            "```json\n"
            "[[...], [...]]\n"
            "```"
        )

    # Strategy 6: Analogy / Object Object-Centric
    elif strategy == "analogy":
        system_content = "You are an Object-Oriented Reasoning AI. You perceive the grid as objects (colors) on a background (usually 0). Objects can move, copy, change color, or interact."
        user_content = (
            f"Object Transformation Examples:\n{train_str}\n"
            f"Apply the logic to this Test Input:\n{test_input_str}\n"
            "Identify the objects and their behaviors. Return the final configuration of the grid.\n"
            "The final output must be wrapped in a code block:\n"
            "```json\n"
            "[[...]]\n"
            "```"
        )

    else:
        # Fallback
        return construct_prompt(d, strategy="baseline")

    messages = [
        {"role": "system", "content": system_content},
        {"role": "user", "content": user_content}
    ]
    return messages


def parse_output(text):
    """
    Parses the LLM output to extract a 2D list (grid).
    Robust against Markdown, text wrappers, and loose formatting.
    """
    try:
        # 1. Look for explicit JSON/Code blocks first
        code_block_pattern = r"```(?:json|python)?\s*(\[[\s\S]*?\])\s*```"
        match = re.search(code_block_pattern, text)
        if match:
            text = match.group(1)

        # 2. Look for the largest outer bracket structure [[...]]
        # This regex finds the first occurrence of nested brackets starting with [[
        list_pattern = r"(\[\s*\[[\s\S]*?\]\s*\])"
        match = re.search(list_pattern, text)

        if match:
            candidate = match.group(1)
            # 3. Clean up potential comments or weird whitespace
            candidate = re.sub(r"//.*", "", candidate)  # remove JS style comments
            # 4. Use ast.literal_eval for safe Python parsing (handles trailing commas better than json)
            grid = ast.literal_eval(candidate)

            # Validation: Ensure it's a list of lists of ints
            if isinstance(grid, list) and all(isinstance(row, list) for row in grid):
                return grid

        return []  # Parse failed
    except Exception as e:
        # print(f"Parse error: {e}") # Optional: Debug logging
        return []