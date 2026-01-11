#!/usr/bin/env python3
"""
Tool to convert input/output grids from JSONL file into images.
Each number represents a different color, similar to ARC (Abstract Reasoning Corpus) visualization.
"""

import json
import os
import argparse
import numpy as np
from matplotlib import pyplot as plt
from matplotlib import colors
from pathlib import Path


# ARC color mapping (0-9): different numbers = different colors
COLOR_MAP = [
    '#000000',  # 0: Black
    '#0074D9',  # 1: Blue
    '#FF4136',  # 2: Red
    '#2ECC40',  # 3: Green
    '#FFDC00',  # 4: Yellow
    '#AAAAAA',  # 5: Grey
    '#F012BE',  # 6: Pink/Magenta
    '#FF851B',  # 7: Orange
    '#7FDBFF',  # 8: Light Blue/Cyan
    '#870C25',  # 9: Dark Red
]

# Extended color map for values > 9 (if needed)
def get_color_for_value(value, max_value=9):
    """Get color for a given value."""
    if value < len(COLOR_MAP):
        return COLOR_MAP[value]
    # For values >= 10, cycle through colors or use grey
    return '#808080'  # Medium grey for unknown values


def grid_to_image(grid, pixel_size=16, show_grid=True):
    """
    Convert a 2D grid (list of lists) to a numpy array for visualization.
    
    Args:
        grid: 2D list of integers
        pixel_size: Size of each pixel in the output image (scaling factor)
        show_grid: Whether to show grid lines
    
    Returns:
        numpy array suitable for imshow
    """
    if not grid or not grid[0]:
        return np.zeros((1, 1), dtype=int)
    
    grid_array = np.array(grid, dtype=int)
    h, w = grid_array.shape
    
    # Scale up the grid for better visibility
    if pixel_size > 1:
        scaled = np.repeat(np.repeat(grid_array, pixel_size, axis=0), pixel_size, axis=1)
    else:
        scaled = grid_array
    
    return scaled


def add_grid_lines(ax, grid, pixel_size=16, line_color='white', linewidth=1):
    """
    Add white grid lines between cells to visualize cell boundaries.
    
    Args:
        ax: matplotlib axes object
        grid: 2D list representing the original grid
        pixel_size: Size of each pixel in the scaled image (not used for positioning, but kept for API consistency)
        line_color: Color of the grid lines
        linewidth: Width of the grid lines
    """
    if not grid or not grid[0]:
        return
    
    rows = len(grid)
    cols = len(grid[0])
    
    # Draw vertical lines (between columns)
    # With extent set to [-0.5, cols-0.5, rows-0.5, -0.5], cell boundaries are at integer coordinates
    # So we draw lines at x = 0.5, 1.5, 2.5, ..., cols-1.5
    for col in range(1, cols):
        x_pos = col - 0.5
        ax.axvline(x_pos, color=line_color, linewidth=linewidth, alpha=0.8, clip_on=True)
    
    # Draw horizontal lines (between rows)
    # With the extent, cell boundaries are at integer coordinates
    # So we draw lines at y = 0.5, 1.5, 2.5, ..., rows-1.5
    for row in range(1, rows):
        y_pos = row - 0.5
        ax.axhline(y_pos, color=line_color, linewidth=linewidth, alpha=0.8, clip_on=True)


def plot_grid_pair(input_grid, output_grid, title_prefix="", save_path=None, pixel_size=16):
    """
    Plot input and output grids side by side.
    
    Args:
        input_grid: 2D list representing input grid
        output_grid: 2D list representing output grid
        title_prefix: Prefix for the title
        save_path: Path to save the image (optional)
        pixel_size: Size of each pixel
    """
    # Create colormap for values 0-9
    cmap = colors.ListedColormap(COLOR_MAP)
    norm = colors.Normalize(vmin=0, vmax=9)
    
    # Convert grids to arrays
    input_array = grid_to_image(input_grid, pixel_size=pixel_size)
    output_array = grid_to_image(output_grid, pixel_size=pixel_size)
    
    # Determine max value in both grids for colormap
    max_val = max(
        np.max(input_array) if input_array.size > 0 else 0,
        np.max(output_array) if output_array.size > 0 else 0,
        9
    )
    
    # Create figure with 2 subplots with spacing for arrow
    fig = plt.figure(figsize=(14, 7), facecolor='black')
    gs = fig.add_gridspec(1, 3, width_ratios=[1, 0.15, 1], wspace=0.1)
    
    ax_input = fig.add_subplot(gs[0])
    ax_output = fig.add_subplot(gs[2])
    
    # Get original grid dimensions for extent calculation
    input_rows = len(input_grid) if input_grid and input_grid[0] else 1
    input_cols = len(input_grid[0]) if input_grid and input_grid[0] else 1
    output_rows = len(output_grid) if output_grid and output_grid[0] else 1
    output_cols = len(output_grid[0]) if output_grid and output_grid[0] else 1
    
    # Plot input
    if input_array.size > 0:
        # Use original grid dimensions for extent so grid lines align properly
        ax_input.imshow(input_array, cmap=cmap, norm=norm, interpolation='nearest', 
                       extent=[-0.5, input_cols - 0.5, 
                              input_rows - 0.5, -0.5])
        # Add grid lines
        add_grid_lines(ax_input, input_grid, pixel_size=pixel_size)
        ax_input.set_title(f"{title_prefix}Input", color='white', fontsize=12, pad=10)
    else:
        ax_input.text(0.5, 0.5, "Empty Input", ha='center', va='center', color='white', fontsize=14)
    ax_input.axis('off')
    ax_input.set_facecolor('black')
    
    # Plot output
    if output_array.size > 0:
        # Use original grid dimensions for extent so grid lines align properly
        ax_output.imshow(output_array, cmap=cmap, norm=norm, interpolation='nearest',
                        extent=[-0.5, output_cols - 0.5,
                               output_rows - 0.5, -0.5])
        # Add grid lines
        add_grid_lines(ax_output, output_grid, pixel_size=pixel_size)
        ax_output.set_title(f"{title_prefix}Output", color='white', fontsize=12, pad=10)
    else:
        ax_output.text(0.5, 0.5, "Empty Output", ha='center', va='center', color='white', fontsize=14)
    ax_output.axis('off')
    ax_output.set_facecolor('black')
    
    # Add arrow in the middle
    ax_arrow = fig.add_subplot(gs[1])
    ax_arrow.axis('off')
    ax_arrow.set_facecolor('black')
    ax_arrow.text(0.5, 0.5, '→', fontsize=36, color='white', 
                  ha='center', va='center', transform=ax_arrow.transAxes)
    
    if save_path:
        plt.savefig(save_path, facecolor='black', dpi=150, bbox_inches='tight')
    else:
        plt.show()
    
    plt.close()


def process_jsonl_file(input_file, output_dir=None, pixel_size=16, max_examples=None):
    """
    Process a JSONL file and generate images for all input/output pairs.
    
    Args:
        input_file: Path to input JSONL file
        output_dir: Directory to save output images (default: "visuals")
        pixel_size: Size of each pixel
        max_examples: Maximum number of examples to process (None for all)
    """
    input_path = Path(input_file)
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_file}")
    
    if output_dir is None:
        output_dir = Path("visuals")
    else:
        output_dir = Path(output_dir)
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # First pass: count total number of tasks to determine padding width
    total_tasks = 0
    with open(input_file, 'r', encoding='utf-8') as f:
        for line in f:
            try:
                data = json.loads(line.strip())
                if data:
                    total_tasks += 1
            except json.JSONDecodeError:
                continue
    
    # Calculate padding width based on total tasks
    padding_width = len(str(total_tasks))
    
    print(f"Processing {input_file}")
    print(f"Total tasks: {total_tasks}")
    print(f"Output directory: {output_dir}")
    print(f"Using {padding_width}-digit padding for task numbers")
    
    example_count = 0
    
    with open(input_file, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            if max_examples and example_count >= max_examples:
                break
            
            try:
                data = json.loads(line.strip())
                if not data:
                    continue
                
                # Create task subdirectory with zero-padded numbering
                task_dir_name = f"task_{line_num:0{padding_width}d}"
                task_dir = output_dir / task_dir_name
                task_dir.mkdir(parents=True, exist_ok=True)
                
                # Process train examples
                if 'train' in data and data['train']:
                    for idx, train_example in enumerate(data['train']):
                        if max_examples and example_count >= max_examples:
                            break
                        
                        input_grid = train_example.get('input', [])
                        output_grid = train_example.get('output', [])
                        
                        if input_grid and output_grid:
                            save_path = task_dir / f"train_{idx}.png"
                            plot_grid_pair(
                                input_grid, 
                                output_grid,
                                title_prefix=f"Task {line_num} Train {idx}: ",
                                save_path=str(save_path),
                                pixel_size=pixel_size
                            )
                            example_count += 1
                            print(f"  Saved: {task_dir_name}/train_{idx}.png")
                
                # Process test examples
                if 'test' in data and data['test']:
                    for idx, test_example in enumerate(data['test']):
                        if max_examples and example_count >= max_examples:
                            break
                        
                        input_grid = test_example.get('input', [])
                        output_grid = test_example.get('output', [])
                        
                        if input_grid and output_grid:
                            save_path = task_dir / f"test_{idx}.png"
                            plot_grid_pair(
                                input_grid,
                                output_grid,
                                title_prefix=f"Task {line_num} Test {idx}: ",
                                save_path=str(save_path),
                                pixel_size=pixel_size
                            )
                            example_count += 1
                            print(f"  Saved: {task_dir_name}/test_{idx}.png")
                
            except json.JSONDecodeError as e:
                print(f"Warning: Failed to parse line {line_num}: {e}")
                continue
            except Exception as e:
                print(f"Error processing line {line_num}: {e}")
                continue
    
    print(f"\nProcessed {example_count} examples")
    print(f"Images saved to: {output_dir}")


def main():
    parser = argparse.ArgumentParser(
        description="Convert input/output grids from JSONL file to images",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process all examples from val.jsonl
  python tools/plotify.py cpjs/prml_pe/val.jsonl
  
  # Specify output directory
  python tools/plotify.py cpjs/prml_pe/val.jsonl -o output_images
  
  # Process only first 5 examples
  python tools/plotify.py cpjs/prml_pe/val.jsonl -n 5
  
  # Use larger pixels (32x32 instead of 16x16)
  python tools/plotify.py cpjs/prml_pe/val.jsonl -p 32
        """
    )
    
    parser.add_argument(
        'input_file',
        type=str,
        help='Path to input JSONL file'
    )
    
    parser.add_argument(
        '-o', '--output',
        type=str,
        default="visuals",
        help='Output directory for images (default: visuals)'
    )
    
    parser.add_argument(
        '-p', '--pixel-size',
        type=int,
        default=16,
        help='Size of each pixel in the output image (default: 16)'
    )
    
    parser.add_argument(
        '-n', '--max-examples',
        type=int,
        default=None,
        help='Maximum number of examples to process (default: all)'
    )
    
    args = parser.parse_args()
    
    try:
        process_jsonl_file(
            args.input_file,
            output_dir=args.output,
            pixel_size=args.pixel_size,
            max_examples=args.max_examples
        )
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0


if __name__ == '__main__':
    exit(main())

