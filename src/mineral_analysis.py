
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

# STEP 1: Load mineral reference data
data = pd.read_csv("data/mineral_spectra.csv")

# STEP 2: Create reference spectra
minerals = data["mineral"].unique()

references = {}

for mineral in minerals:
    references[mineral] = data[
        data["mineral"] == mineral
    ]["reflectance"].to_numpy()

# STEP 3: Calculate Spectral Angle
def calculate_sam(spectrum1, spectrum2):

    denominator = (
        np.linalg.norm(spectrum1) *
        np.linalg.norm(spectrum2)
    )

    if denominator == 0:
        return float("inf")

    cosine = np.dot(spectrum1, spectrum2) / denominator
    cosine = np.clip(cosine, -1.0, 1.0)

    return np.degrees(np.arccos(cosine))

# STEP 4: Create a simulated planetary observation
# This is artificial data, NOT real Mars imagery.

np.random.seed(42)

height = 30
width = 30

mineral_grid = np.zeros((height, width), dtype=int)

for row in range(height):
    for col in range(width):

        if row < 15 and col < 15:
            mineral_grid[row, col] = 0

        elif row < 15:
            mineral_grid[row, col] = 1

        elif col < 15:
            mineral_grid[row, col] = 2

        else:
            mineral_grid[row, col] = np.random.randint(0, 3)

# STEP 5: Generate spectral readings for each pixel
predicted_map = np.zeros((height, width), dtype=int)

# Add noise to simulate measurement variation
for row in range(height):
    for col in range(width):

        true_index = mineral_grid[row, col]
        true_mineral = minerals[true_index]

        pixel_spectrum = (
            references[true_mineral]
            + np.random.normal(0, 0.01, len(references[true_mineral]))
        )

        # Compare pixel with all reference minerals
        scores = {}

        for mineral, reference in references.items():

            scores[mineral] = calculate_sam(
                pixel_spectrum,
                reference
            )

        best_mineral = min(scores, key=scores.get)

        predicted_index = list(minerals).index(best_mineral)

        predicted_map[row, col] = predicted_index

# STEP 6: Display mineral distribution map
colors = ["green", "blue", "gold"]

cmap = ListedColormap(colors)

plt.figure(figsize=(9, 7))

plt.imshow(
    predicted_map,
    cmap=cmap,
    interpolation="nearest",
    vmin=0,
    vmax=len(minerals) - 1
)

plt.title("PLANETMINER AI - Simulated Mineral Map")
plt.xlabel("Pixel Position")
plt.ylabel("Pixel Position")

colorbar = plt.colorbar(
    ticks=range(len(minerals))
)

colorbar.ax.set_yticklabels(minerals)

plt.tight_layout()
plt.show()

print("PlanetMiner AI: Mineral Mapping Completed!")