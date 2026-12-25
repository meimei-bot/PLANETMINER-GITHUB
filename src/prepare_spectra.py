import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Load datasets
crism_data = pd.read_csv("data/crism/mars_pixel_spectrum.csv")
reference_data = pd.read_csv("data/mineral_spectra.csv")

# Select overlapping CRISM wavelengths
overlap_data = crism_data[
    (crism_data["Wavelength_nm"] >= 1000) &
    (crism_data["Wavelength_nm"] <= 1800)
].copy()

common_wavelengths = overlap_data["Wavelength_nm"].to_numpy()

# Plot CRISM spectrum
plt.figure(figsize=(12, 6))

plt.plot(
    common_wavelengths,
    overlap_data["Reflectance"],
    label="CRISM Pixel Spectrum",
    color="black",
    linewidth=2
)

# Plot reference mineral spectra
for mineral in reference_data["mineral"].unique():

    mineral_data = reference_data[
        reference_data["mineral"] == mineral
    ].sort_values("wavelength")

    interpolated_reflectance = np.interp(
        common_wavelengths,
        mineral_data["wavelength"],
        mineral_data["reflectance"]
    )

    plt.plot(
        common_wavelengths,
        interpolated_reflectance,
        label=mineral
    )

plt.xlabel("Wavelength (nm)")
plt.ylabel("Reflectance")
plt.title("CRISM Spectrum vs Reference Mineral Spectra")
plt.legend()
plt.grid(True)

plt.savefig("data/crism/crism_reference_comparison.png")
plt.show()

print("CRISM and reference comparison completed!")