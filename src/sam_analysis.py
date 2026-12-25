import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

crism_data = pd.read_csv("data/crism/mars_pixel_spectrum.csv")
reference_data = pd.read_csv("data/mineral_spectra.csv")

overlap_data = crism_data[
    (crism_data["Wavelength_nm"] >= 1000) &
    (crism_data["Wavelength_nm"] <= 1800)
].copy()

wavelengths = overlap_data["Wavelength_nm"].to_numpy()
crism_spectrum = overlap_data["Reflectance"].to_numpy()

def spectral_angle_mapper(spectrum1, spectrum2):

    dot_product = np.dot(spectrum1, spectrum2)
    norm1 = np.linalg.norm(spectrum1)
    norm2 = np.linalg.norm(spectrum2)

    cosine_similarity = dot_product / (norm1 * norm2)
    cosine_similarity = np.clip(cosine_similarity, -1, 1)

    return np.degrees(np.arccos(cosine_similarity))


results = {}

for mineral in reference_data["mineral"].unique():

    mineral_data = reference_data[
        reference_data["mineral"] == mineral
    ].sort_values("wavelength")

    reference_spectrum = np.interp(
        wavelengths,
        mineral_data["wavelength"],
        mineral_data["reflectance"]
    )

    angle = spectral_angle_mapper(
        crism_spectrum,
        reference_spectrum
    )

    results[mineral] = angle

# Display results
print("SAM Mineral Comparison Results")

for mineral, angle in results.items():
    print(f"{mineral}: {angle:.4f} degrees")

# Plot results
plt.figure(figsize=(9, 5))

plt.bar(results.keys(), results.values())

plt.xlabel("Mineral Reference")
plt.ylabel("SAM Angle (degrees)")
plt.title("Experimental SAM Comparison")
plt.grid(axis="y", alpha=0.3)

plt.savefig("data/crism/sam_comparison.png")
plt.show()

print("\nSAM graph saved successfully!")