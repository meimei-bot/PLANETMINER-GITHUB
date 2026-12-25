
import spectral
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# STEP 1: Locate CRISM header file
header_path = "data/crism/frt0001cab0_07_if163j_mtr3.hdr"

if not os.path.exists(header_path):
    print("CRISM header file not found!")

else:
    print("CRISM header file found!")

    # STEP 2: Open CRISM hyperspectral image
    image = spectral.open_image(header_path)

    # STEP 3: Display image information
    print("\nCRISM IMAGE INFORMATION")
    print("-----------------------")

    print("Image dimensions:", image.shape)
    print("Number of rows:", image.shape[0])
    print("Number of columns:", image.shape[1])
    print("Number of spectral bands:", image.shape[2])

    # STEP 4: Read wavelength information
    wavelengths = image.metadata.get("wavelength")

    if not wavelengths:
        print("Wavelength information not found!")

    else:
        wavelengths_nm = np.array(wavelengths, dtype=float)

        print("\nFirst 5 wavelengths:", wavelengths[:5])
        print("Last 5 wavelengths:", wavelengths[-5:])

        # STEP 5: Select middle spectral band
        middle_band = image.shape[2] // 2

        print("\nSelected middle band:", middle_band)

        # STEP 6: Read middle band
        mars_image = np.asarray(
            image.read_band(middle_band),
            dtype=float
        )

        # STEP 7: Remove invalid pixels
        valid_pixels = mars_image[
            np.isfinite(mars_image) &
            (mars_image != 65535)
        ]

        if valid_pixels.size == 0:
            print("No valid pixels found!")

        else:
            # STEP 8: Calculate display limits
            vmin = np.percentile(valid_pixels, 2)
            vmax = np.percentile(valid_pixels, 98)

            print("\nMinimum pixel value:", np.min(valid_pixels))
            print("Maximum pixel value:", np.max(valid_pixels))
            print("Display minimum:", vmin)
            print("Display maximum:", vmax)

            # STEP 9: Display grayscale image
            plt.figure(figsize=(10, 7))

            plt.imshow(
                mars_image,
                cmap="gray",
                vmin=vmin,
                vmax=vmax
            )

            plt.title(f"Mars CRISM Observation - Band {middle_band}")
            plt.xlabel("Image Columns")
            plt.ylabel("Image Rows")
            plt.colorbar(label="I/F value")
            plt.tight_layout()

            plt.savefig(
                "data/crism/mars_preview.png",
                dpi=150
            )

            plt.show()

            print("\nMars image preview saved successfully!")

            # STEP 10: Select RGB target wavelengths
            target_wavelengths = [2300, 1500, 1000]
            band_indices = []

            print("\nSELECTED RGB BANDS")
            print("------------------")

            for target in target_wavelengths:
                band_index = np.argmin(
                    np.abs(wavelengths_nm - target)
                )

                band_indices.append(band_index)

                print(
                    f"Target: {target} nm | "
                    f"Band: {band_index} | "
                    f"Actual wavelength: "
                    f"{wavelengths_nm[band_index]:.2f} nm"
                )

            # STEP 11: Read RGB bands
            red_band = np.asarray(
                image.read_band(band_indices[0]),
                dtype=float
            )

            green_band = np.asarray(
                image.read_band(band_indices[1]),
                dtype=float
            )

            blue_band = np.asarray(
                image.read_band(band_indices[2]),
                dtype=float
            )

            # STEP 12: Identify valid RGB pixels
            valid_mask = (
                np.isfinite(red_band) &
                np.isfinite(green_band) &
                np.isfinite(blue_band) &
                (red_band != 65535) &
                (green_band != 65535) &
                (blue_band != 65535)
            )

            # STEP 13: Normalize RGB bands
            def normalize_band(band, mask):
                valid_values = band[mask]

                lower = np.percentile(valid_values, 2)
                upper = np.percentile(valid_values, 98)

                if upper <= lower:
                    return np.zeros_like(band)

                normalized = (band - lower) / (upper - lower)

                return np.clip(normalized, 0, 1)

            red = normalize_band(red_band, valid_mask)
            green = normalize_band(green_band, valid_mask)
            blue = normalize_band(blue_band, valid_mask)

            # STEP 14: Create false-colour RGB image
            rgb_image = np.stack(
                [red, green, blue],
                axis=-1
            )

            rgb_image[~valid_mask] = 0

            plt.figure(figsize=(10, 7))
            plt.imshow(rgb_image)

            plt.title("Mars CRISM False-Colour Image")
            plt.xlabel("Image Columns")
            plt.ylabel("Image Rows")
            plt.tight_layout()

            output_path = "data/crism/mars_false_color.png"

            plt.savefig(
                output_path,
                dpi=150,
                bbox_inches="tight"
            )

            plt.show()

            print("\nFalse-colour Mars image saved successfully!")
            print("Saved location:", output_path)

            # STEP 15: Extract spectral signature of one pixel
            row = 293
            column = 362

            pixel_spectrum = np.asarray(
                image.read_pixel(row, column),
                dtype=float
            )

            valid_spectrum = (
                np.isfinite(pixel_spectrum) &
                (pixel_spectrum != 65535)
            )

            if np.sum(valid_spectrum) == 0:
                print("No valid spectral measurements at this pixel!")

            else:
                # STEP 16: Plot spectral signature
                plt.figure(figsize=(12, 6))

                plt.plot(
                    wavelengths_nm[valid_spectrum],
                    pixel_spectrum[valid_spectrum]
                )

                plt.title("Spectral Signature of a Mars Pixel")
                plt.xlabel("Wavelength (nm)")
                plt.ylabel("Reflectance / I-F Value")
                plt.grid(True)
                plt.tight_layout()

                plt.savefig(
                    "data/crism/mars_pixel_spectrum.png",
                    dpi=150
                )

                plt.show()

                print("\nSpectral signature extracted successfully!")
                print(
                    "Number of valid measurements:",
                    np.sum(valid_spectrum)
                )

                # STEP 17: Save spectral signature as CSV
                spectrum_data = pd.DataFrame({
                    "Wavelength_nm": wavelengths_nm[valid_spectrum],
                    "Reflectance": pixel_spectrum[valid_spectrum]
                })

                csv_path = "data/crism/mars_pixel_spectrum.csv"

                spectrum_data.to_csv(
                    csv_path,
                    index=False
                )

                print("\nSpectral data saved successfully!")
                print("CSV location:", csv_path)
