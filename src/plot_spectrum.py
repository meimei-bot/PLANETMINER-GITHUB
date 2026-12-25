
import pandas as pd
import matplotlib.pyplot as plt
import os

# STEP 1: Locate the saved spectral CSV
csv_path = "data/crism/mars_pixel_spectrum.csv"

# STEP 2: Check whether the file exists
if not os.path.exists(csv_path):
    print("Spectral CSV file not found!")

else:
    print("Spectral CSV file found!")

    # STEP 3: Load the spectral data
    spectrum_data = pd.read_csv(csv_path)

    # STEP 4: Display basic information
    print("\nSPECTRAL DATA INFORMATION")
    print("-------------------------")

    print("Number of measurements:", len(spectrum_data))
    print("\nFirst five measurements:")
    print(spectrum_data.head())

    # STEP 5: Extract columns
    wavelengths = spectrum_data["Wavelength_nm"]
    reflectance = spectrum_data["Reflectance"]

    # STEP 6: Plot the spectral curve
    plt.figure(figsize=(12, 6))

    plt.plot(wavelengths, reflectance)

    plt.title("Mars Pixel Spectral Signature - From CSV")
    plt.xlabel("Wavelength (nm)")
    plt.ylabel("Reflectance / I-F Value")

    plt.grid(True)
    plt.tight_layout()

    # STEP 7: Save the graph
    plt.savefig(
        "data/crism/mars_pixel_spectrum_from_csv.png",
        dpi=150
    )

    plt.show()

    print("\nSpectral graph generated successfully!")
    print("CSV data loaded and plotted successfully!")
