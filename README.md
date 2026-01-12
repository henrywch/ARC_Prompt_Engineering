# ARC Prompt Engineering

## Introduction

This project explores **Prompt Engineering** strategies to solve the **Abstraction and Reasoning Corpus (ARC-AGI)** benchmark. ARC challenges AI systems to solve open-ended spatial reasoning problems from very few examples.

We implemented and evaluated a robust evaluation pipeline with multiple prompting strategies, ranging from simple few-shot baselines to advanced **Chain of Thought (CoT)** methods enriched with domain knowledge (Geometry, Object Dynamics) and **3D Spatial Abstraction**.

Key strategies explored:
- **Baseline:** Direct few-shot learning.
- **Chain of Thought (CoT):** Step-by-step reasoning with rule categorization.
- **3D Spatial Abstraction:** Encouraging the model to visualize 2D grids as 3D cubes to solve occlusion and movement tasks.
- **Double-Turn Verification:** A self-correction mechanism where the model verifies its rule on training data before final prediction.

## Paper

The detailed findings, methodology, and quantitative analysis are presented in our paper:

📄 **[Evaluating Prompt Engineering for ARC-AGI: 3D Spatial Abstraction and the Limits of Self-Correction](paper/Evaluating%20Prompt%20Engineering%20for%20ARC-AGI%203D%20Spatial%20Abstraction%20and%20the%20Limits%20of%20Self-Correction.pdf)**

The paper discusses:
- The evolution of CoT prompts.
- Quantitative comparison of 6 strategies (Baseline, CoT, Role Play, Python Coder, etc.).
- Analysis of success cases (using 3D abstraction) and failure cases (abstract logic).
- The high cost and limited effectiveness of multi-turn self-correction.

## Quickstart

### Prerequisites
- Python 3.8+
- Dependencies: `openai`, `matplotlib`

```bash
pip install openai matplotlib
```

### Configuration
1. Ensure you have an OpenAI-compatible API key (e.g., DeepSeek).
2. Open `test_prompt.py` and `test_prompt_double_turns.py`.
3. Update the `API_KEY` and `BASE_URL` variables with your credentials.

### Running Evaluations

**1. Standard Strategies (Single Turn)**
Run the main evaluation script to test strategies like Baseline, CoT, Role Play, etc.
```bash
python test_prompt.py
```
*Note: You can uncomment/comment specific strategies in the `main()` function of the script.*

**2. Double-Turn Verification Strategy**
Run the specialized script for the self-correction experiment:
```bash
python test_prompt_double_turns.py
```

**3. Plotting Results**
Analysis scripts are available in the `tools/` directory to generate performance plots from the logs.

## Conclusion

Our experiments demonstrate that while LLMs struggle with raw spatial reasoning, **3D Spatial Abstraction** significantly boosts performance on complex tasks, achieving a peak accuracy of **56.67%**.

However, our **Double-Turn Verification** experiment revealed that LLMs often fail to self-correct fundamental reasoning errors even when explicitly prompted with feedback, leading to increased computational costs without proportional accuracy gains. Future work points towards "Program of Thought" (Python Coder) and integrating vision models.
