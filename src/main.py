
import pandas as pd
import matplotlib.pyplot as plt

# STEP 1: Load mineral data
data = pd.read_csv("data/mineral_spectra.csv")

# STEP 2: Display project title
print("====================================")
print("          PLANETMINER AI")
print("     Mineral Spectral Explorer")
print("====================================")

# STEP 3: Display mineral data
print("\nMineral Data:")
print(data)

# STEP 4: Create graph
plt.figure(figsize=(10, 6))

# STEP 5: Plot individual mineral signatures
for mineral in data["mineral"].unique():

    mineral_data = data[data["mineral"] == mineral]

    plt.plot(
        mineral_data["wavelength"],
        mineral_data["reflectance"],
        marker="o",
        linewidth=2,
        label=mineral
    )

# STEP 6: Add graph information
plt.title("PlanetMiner AI - Mineral Spectral Signatures")
plt.xlabel("Wavelength (nm)")
plt.ylabel("Reflectance")
plt.legend()
plt.grid(True)

# STEP 7: Display graph
plt.tight_layout()
plt.show()
