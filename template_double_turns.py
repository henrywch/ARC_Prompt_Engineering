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



def grid_to_3d_concept():
    """Returns a conceptual explanation of 3D grid layering."""
    return (
        "CONCEPTUAL TOOL: 3D CUBE VISUALIZATION\n"
        "If the pattern is hard to see in 2D, imagine the grid as a 3D CUBE with size (height, width, 10).\n"
        "The Z-axis represents the 10 colors (0-9). Each color exists on its own transparent layer.\n"
        "- Layer 0: Background\n"
        "- Layer 1: Blue pixels\n"
        "- ...\n"
        "- Layer 9: Maroon pixels\n\n"
        "Operations can happen BETWEEN layers:\n"
        "- Projection: 'Squash' Layer 2 down onto Layer 1.\n"
        "- Occlusion: Layer 5 is 'above' Layer 3, hiding it.\n"
        "- Interaction: If a pixel exists in Layer 1 AND Layer 2 at the same (x,y), create a pixel in Layer 3.\n"
        "- Movement: A shape in Layer 4 moves right until it hits a shape in Layer 8."
    )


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
            "Tasks vary in complexity from simple pattern matching to multi-step logical reasoning.\n\n"
            "Here is a Knowledge Base of common ARC transformation rules. Use these as a reference guide:\n"
            "1. GEOMETRY (Non-Additive): \n"
            "   - Rotation: Rotating the grid or object 90/180/270 degrees.\n"
            "   - Reflection: Mirroring horizontally, vertically, or diagonally.\n"
            "   - Transpose: Swapping rows and columns.\n"
            "   - Rescaling/Zoom: Upscaling pixels into blocks (2x2, 3x3) or downsampling.\n"
            "   - Cropping: Extracting a specific subgrid (e.g., the non-black object).\n\n"
            "2. EXPANSION & FILL (Additive):\n"
            "   - Repetition: Repeating a pattern to fill the grid.\n"
            "   - Flood Fill: Filling bounded areas with a color.\n"
            "   - Texture Fill: Replacing a color/region with a checkerboard or specific texture.\n"
            "   - Ray Casting: Projecting lines from points until they hit a boundary.\n"
            "   - Diagonal Propagation: Extending pixels diagonally.\n\n"
            "3. DYNAMICS (Movement):\n"
            "   - Gravity: Objects falling to the bottom.\n"
            "   - Translation: Moving objects by a fixed offset.\n"
            "   - Attraction: Objects moving towards specific targets.\n\n"
            "4. LOGIC & ARITHMETIC:\n"
            "   - Boolean Ops: XOR/AND between two layers/shapes.\n"
            "   - Color Mapping: Swapping specific colors (e.g., all 5s become 8s).\n"
            "   - Denoising: Removing isolated single pixels.\n"
            "   - Odd One Out: Identifying and keeping only the unique object.\n\n"
            "5. ABSTRACTION:\n"
            "   - Histogram: Counting color frequencies and creating a bar chart.\n"
            "   - Pathfinding: Drawing the shortest path between two points.\n"
            "   - Summarization: Reducing a large grid to a small map of object positions.\n\n"
            f"{grid_to_3d_concept()}\n\n"
            "The final rule might be simple (one category) or a composite of multiple steps. "
            "Focus on precise object-centric logic."
        )
        user_content = (
            f"{train_str}"
            f"Test Input:\n{test_input_str}\n\n"
            "### Instructions ###\n"
            "Step 1: INITIAL SCAN (Pattern Recognition). Look for simple, single-step rules FIRST. Is it just rotation? Is it just color swapping? If yes, apply it immediately. DO NOT OVERTHINK simple tasks.\n"
            "Step 2: DEEP ANALYSIS & VERIFICATION. If simple logic fails, analyze using the 5 Knowledge Base categories. Hypothesize a rule and **VERIFY** it against **ALL** training examples. Does it explain every pixel change?\n"
            "Step 3: 3D ABSTRACTION (For Complex/Maze Tasks). If standard rules fail, visualize the grid as a 3D Cube (x, y, color_layer). Are objects moving on different layers? Are they colliding? Use the Z-axis view to solve the maze/interaction.\n"
            "Step 4: VERIFICATION (CRITICAL). Apply your hypothesized rule to the LAST Training Example. Check if your result matches the Ground Truth for that example. Output this verification step explicitly.\n"
            "Step 5: EXECUTION. Apply the verified rule to the Test Input step-by-step.\n"
            "Step 6: OUTPUT. Format your response strictly as follows:\n\n"
            "### VERIFICATION ###\n"
            "```json\n"
            "[[...]]\n"
            "```\n"
            "(Result of applying rule to Last Training Input)\n\n"
            "### FINAL SOLUTION ###\n"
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


def parse_verification(text):
    """
    Parses the Verification grid from the LLM output.
    Looks for the ### VERIFICATION ### section.
    """
    try:
        if "### VERIFICATION ###" not in text:
            return []
        
        # Split and take the content between VERIFICATION and FINAL SOLUTION (or end)
        content = text.split("### VERIFICATION ###")[1]
        if "### FINAL SOLUTION ###" in content:
            content = content.split("### FINAL SOLUTION ###")[0]
            
        # Extract grid
        code_block_pattern = r"```(?:json|python)?\s*(\[[\s\S]*?\])\s*```"
        matches = re.findall(code_block_pattern, content)
        if matches:
            candidate = matches[-1] # Take the last block in this section
        else:
             # Fallback to loose bracket finding
            list_pattern = r"(\[\s*\[[\s\S]*?\]\s*\])"
            match = re.search(list_pattern, content)
            if match:
                candidate = match.group(1)
            else:
                return []

        candidate = re.sub(r"//.*", "", candidate)
        grid = ast.literal_eval(candidate)
        
        if isinstance(grid, list) and all(isinstance(row, list) for row in grid):
            return grid
            
        return []
    except Exception:
        return []


def parse_output(text):
    """
    Parses the LLM output to extract a 2D list (grid).
    Robust against Markdown, text wrappers, and loose formatting.
    """
    try:
        # 0. Check for explicit "FINAL SOLUTION" marker
        if "### FINAL SOLUTION ###" in text:
            # Only parse text after this marker
            text = text.split("### FINAL SOLUTION ###")[1]

        # 1. Look for explicit JSON/Code blocks first
        # We find ALL matches and take the LAST one, as CoT might have intermediate examples
        code_block_pattern = r"```(?:json|python)?\s*(\[[\s\S]*?\])\s*```"
        matches = re.findall(code_block_pattern, text)
        if matches:
            text = matches[-1] # Take the last code block found

        # 2. Look for the largest outer bracket structure [[...]] if code block parsing failed or wasn't clean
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
