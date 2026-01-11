# ARC Task Rule Summaries

Here are the deduced transformation rules for the 30 ARC tasks in `val.jsonl`.

1.  **Intersection**: Extend the vertical lines of teal (8) and horizontal lines of red (2). Mark their intersection points with yellow (4).
2.  **Pattern Repetition**: Identify the repeating row pattern in the input (blue 1s). Replicate this pattern to fill the larger output grid, changing the color to red (2).
3.  **Diagonal Propagation**: For every non-zero pixel `(r, c)` with value `v` in the 3x3 input, fill the corresponding diagonal in the 6x6 output (cells `(r+k, c+k)`) with value `v`.
4.  **Gravity**: All non-zero pixels fall to the bottom of their respective columns, stacking up and preserving their vertical order.
5.  **2x Upscale with Mirroring**: Create a 2x2 block of the input grid where the top-right is a horizontal reflection, bottom-left is a vertical reflection, and bottom-right is a 180-degree rotation (or both reflections).
6.  **Odd One Out**: Given three 3x3 stacked blocks, output the block that is unique or "odd" based on connectivity or symmetry (often the one with disconnected minority pixels or specific asymmetry).
7.  **Layer XOR/AND**: Overlay the two 3x3 input patterns. Output red (2) where **both** layers are background (0). Otherwise output 0.
8.  **Difference Highlight**: Compare the left and right 3x3 patterns (separated by a column). Output red (2) where they differ, and black (0) where they are identical.
9.  **Vertical Reflection**: Mirror the input grid vertically and append it to the bottom.
10. **Quadrant Corner Swap**: The grid is divided into four quadrants by a cross of 7s. Replace the 7s inside each quadrant with the color of the corner pixel from the diagonally opposite quadrant.
11. **Rotational Expansion**: Expand the 3x3 input to 6x6. Top-Left is Input. Top-Right is Input rotated 90° CW. Bottom-Left is Input rotated 90° CCW. Bottom-Right is Input rotated 180°.
12. **Crop to Content**: Extract the smallest rectangular subgrid that contains all non-background (non-1) pixels. Replace background pixels within the crop with 0.
13. **Color Inversion Map**: Invert the grid pattern (0 becomes color, color becomes 0). The new color is determined by a fixed mapping (5→4, 8→2, 3→1).
14. **Drop Down 2**: Move all blue (1) pixels down by exactly 2 rows, overlaying (replacing) any pixels at the destination.
15. **2x Downsample**: Create a 3x3 output from 6x6 input by taking pixels at even indices `(2r, 2c)`.
16. **Transpose**: Output is the transpose of the input grid (rows become columns).
17. **Conditional Fill**: Identify connected components of magenta (6). Replace each component with the color of its adjacent neighbor (ignoring the orange 7 walls).
18. **Symbol Expansion**: Replace each pixel with a 3x2 block pattern specific to its color (e.g., 2 becomes a hollow diamond/O shape, 8 becomes corners).
19. **Pixel Expansion**: Expand each pixel into a 2x2 block. 0 becomes 2x2 0s. 5 becomes a 2x2 checkerboard of `1 2 / 2 1`.
20. **Color Histogram**: Create a bar chart where columns represent colors present in the input (ordered by frequency). The height of the bar equals the count of that color.
21. **Maze Pathfinding**: Find the shortest path between the two red (2) markers on the gray (5) grid. Mark the path with alternating yellow (4) and orange (7).
22. **Bouncing Rays**: Emitters (8 and 3) shoot diagonal rays upwards (45°). Rays reflect off the grid boundaries. Mark intersections of rays with magenta (6).
23. **Bucket Fill**: Flood fill yellow (4) from red (2) sources downwards/outwards, bounded by blue (1) walls.
24. **Magnetic Attraction**: Move blue (1) pixels horizontally towards the nearest red (2) block until they are adjacent.
25. **Texture Fill**: Fill the quadrants defined by the yellow (3) cross with a specific 4-based texture pattern (looks like a checkerboard or cellular automata expansion).
26. **Denoising/Tile Extraction**: Identify the underlying repeating 8x8 tile in the noisy input grid and output the clean tile.
27. **Window Counting/Summary**: Analyze the content of 3 distinct windows in the input. Output a 3x3 summary grid where rows correspond to windows and values represent specific properties (likely count or dominant color).
28. **Denoise**: Remove isolated single pixels (noise) that do not have immediate neighbors of the same color. Preserve larger connected components.
29. **Checkerboard Mask**: Apply a checkerboard pattern to the regions of teal (8), turning half of the pixels into yellow (4).
30. **Object Summary**: Compress the 16x16 grid into a small 4x4 or similar grid that summarizes the relative positions and identities of the distinct colored objects (2, 3, 4) in the input.

---

## Generalized Rule Categories

Based on the 30 tasks above, we can classify the transformations into the following generalized categories:

### 1. Geometric Transformations (Non-Add Operations)
Operations that transform the grid structure or orientation without adding new semantic content.
*   **Rotation**: Rotating the grid or sub-grids (Task 11).
*   **Reflection/Mirroring**: Reflecting the grid vertically or horizontally (Task 5, 9).
*   **Transpose**: Swapping rows and columns (Task 16).
*   **Rescaling/Downsampling**: Reducing grid size by sampling (Task 15).
*   **Cropping**: Reducing grid size to the bounding box of non-background content (Task 12).

### 2. Pattern Expansion & Infilling (Add Operations)
Operations that generate new pixels based on existing seeds or patterns.
*   **Upscaling/Pixel Expansion**: Expanding single pixels into larger blocks or patterns (Task 5, 18, 19).
*   **Pattern Repetition/Tiling**: Repeating a small seed pattern to fill a larger area (Task 2).
*   **Flood Fill/Bucket Fill**: Filling bounded areas with color (Task 23).
*   **Texture/Pattern Fill**: Filling regions with a specific texture or checkerboard pattern (Task 25, 29).
*   **Diagonal Propagation**: Extending pixels diagonally (Task 3).
*   **Ray Casting**: Projecting lines from points until they hit boundaries or intersect (Task 1, 22).

### 3. Object Dynamics (Movement)
Operations involving the movement of objects within the grid.
*   **Gravity**: Objects falling to the bottom (Task 4).
*   **Translation/Shift**: Moving objects by a fixed offset (Task 14).
*   **Attraction/Magnetism**: Objects moving towards target objects (Task 24).

### 4. Logical & Arithmetic Operations
Operations involving logical comparison or combination of multiple layers or objects.
*   **Boolean Operations (XOR/AND)**: Combining two patterns/layers based on overlap logic (Task 7).
*   **Difference Finding**: highlighting differences between two compared patterns (Task 8).
*   **Color Mapping/Inversion**: Swapping colors based on a global rule (Task 13).
*   **Conditional Replacement**: Changing object color based on neighbors or context (Task 17, 10).
*   **Denoising**: Removing outliers or noise based on connectivity rules (Task 26, 28).
*   **Odd One Out**: Selecting one object out of a set based on a unique property (Task 6).

### 5. Data Abstraction & Summarization
Operations that convert the grid into a summary statistic or abstract representation.
*   **Histogram**: Counting pixel frequencies and representing them as bars (Task 20).
*   **Object Summary/Map**: Creating a low-resolution map of object positions or identities (Task 30).
*   **Window Summarization**: Aggregating features from different sub-windows (Task 27).
*   **Pathfinding**: Finding and marking a path between two points (Task 21).

### Task Mapping Table
| Category | Task IDs | Count |
| :--- | :--- | :--- |
| **Geometry** | 5, 9, 11, 12, 15, 16 | 6 |
| **Expansion/Fill** | 1, 2, 3, 18, 19, 22, 23, 25, 29 | 9 |
| **Dynamics** | 4, 14, 24 | 3 |
| **Logic/Arithmetic** | 6, 7, 8, 10, 13, 17, 26, 28 | 8 |
| **Abstraction** | 20, 21, 27, 30 | 4 |
| **Total** | | **30** |
