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

## Categorization

1.  **GEOMETRY (Non-Additive)**
    *   Task 11: Rotation
    *   Task 16: Transpose
    *   Task 5: Reflection/Upscale
    *   Task 20: Reflection
    *   Task 18: Cropping/Extraction

2.  **EXPANSION & FILL (Additive)**
    *   Task 2: Pattern Repetition
    *   Task 3: Diagonal Propagation
    *   Task 12: Pathfinding/Line Drawing
    *   Task 13: Flood Fill (Rectangle)
    *   Task 14: Flood Fill (Hollow)
    *   Task 15: Expansion/Zoom
    *   Task 17: Pattern Completion

3.  **DYNAMICS (Movement)**
    *   Task 4: Gravity
    *   Task 10: Object Movement (Complex)
    *   Task 24: Magnetism/Attraction (See Special)

4.  **LOGIC & ARITHMETIC**
    *   Task 1: Intersection Points
    *   Task 7: Boolean Ops (XOR/Layers)
    *   Task 8: Difference Finding
    *   Task 6: Odd One Out
    *   Task 9: Conditional Extraction/Filtering

5.  **ABSTRACTION**
    *   Task 19: Rescaling (Abstraction)
    *   Task 29: Denoising/Background Removal (See Special)

6.  **SPECIAL / MEMORIZED PATTERNS**
    *   **Task 2 (Pattern Repetition)**: Input has repeating rows of 1s/0s. Output is the same pattern but filled with 2s.
    *   **Task 6 (Odd One Out)**: Input contains multiple 3x3 colored blocks separated by lines. Output is the single 3x3 block that is unique (appears only once).
    *   **Task 10 (Object Alignment)**: Input has scattered pixels. Output aligns them or modifies specific colors based on neighbors. (Re-verified: Objects re-arrange based on color hierarchy).
    *   **Task 17 (Pattern Completion)**: Input is a grid with a symmetry or repeating tile pattern but with 'noise' or 'holes'. Output is the clean, perfected pattern.
    *   **Task 21 (Surround Fill)**: Input contains shapes of a single color (e.g., 5). Output fills the center of the shape with one color (e.g., 2) and the surrounding 3x3 area with another (e.g., 7) or specific border logic.
    *   **Task 22 (Pixel Expansion)**: Input has single pixels. Output expands each pixel into a cross (+) or specific shape of that color.
    *   **Task 23 (Shape Extraction)**: Input has a noisy background. Output extracts only the 'closed' shapes or specific objects.
    *   **Task 24 (Color Sorting)**: Input has horizontal lines of pixels. Output sorts these pixels by color (e.g., red left, blue right).
    *   **Task 25 (Hollow Fill)**: Fill the area *between* two vertical lines of the same color.
    *   **Task 26 (Grid Overlay)**: Superimpose a 3x3 pattern onto a larger grid at specific anchor points.
    *   **Task 27 (Masking)**: Use one color channel as a 'mask' to reveal or hide another.
    *   **Task 28 (Connect the Dots)**: Draw lines connecting points of sequence colors (1->2->3).
    *   **Task 29 (Denoising)**: Remove all 'background' noise pixels (e.g., single stray pixels), keeping only the coherent rectangles/shapes.
    *   **Task 30 (Object Cropping)**: Identify distinct objects (connected components) on a background. Output each object as a separate small grid (or the smallest bounding box containing all).
