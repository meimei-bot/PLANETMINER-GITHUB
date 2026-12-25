# PLANETMINER AI
### Transforming Hyperspectral Data into Planetary Insights

## 1. Project Overview

PlanetMiner AI is a software-based planetary exploration prototype designed to analyse hyperspectral data of Mars and explore possible mineral signatures.

The system uses hyperspectral observations from NASA's Compact Reconnaissance Imaging Spectrometer for Mars (CRISM), aboard the Mars Reconnaissance Orbiter (MRO).

It provides an interactive dashboard for visualising Martian surface data, extracting pixel-level spectral information and comparing observed spectra with reference mineral spectra.

## 2. Problem Statement

Analysing planetary hyperspectral data can be complex because it contains information across hundreds of spectral bands. Researchers need suitable tools to visualise this data, examine spectral patterns and compare them with known mineral signatures.

PlanetMiner AI aims to simplify this process through an interactive platform for hyperspectral data exploration and experimental spectral similarity analysis.

## 3. Objectives

- Visualise Martian hyperspectral observations.
- Explore grayscale and false-colour surface images.
- Extract spectral information from selected pixels.
- Compare observed spectra with reference mineral spectra.
- Demonstrate Spectral Angle Mapper (SAM) analysis.
- Provide an interactive and user-friendly dashboard.

## 4. Key Features

- Mission Overview
- 3D Mars Explorer
- Mars Surface Explorer
- Hyperspectral Analysis
- Pixel Explorer
- Spectral Angle Mapper Comparison
- Methodology and Future Development

## 5. Technologies Used

- Python
- Streamlit
- NumPy
- Pandas
- Matplotlib
- Plotly
- Spectral Python
- Pillow

## 6. Dataset

PlanetMiner AI uses hyperspectral observations from the Compact Reconnaissance Imaging Spectrometer for Mars (CRISM), an instrument aboard NASA's Mars Reconnaissance Orbiter (MRO).

**Observation ID:** `frt0001cab0_07_if163j_mtr3`

**Observation dimensions:**
- 587 rows
- 725 columns
- 489 spectral bands

**Dataset availability:**

The original CRISM `.img` hyperspectral data file is approximately 793 MB and is not included in this GitHub repository because GitHub restricts individual files larger than 100 MB in standard Git repositories.

The corresponding `.hdr` metadata file and available preview and analysis files are included.

To run the complete hyperspectral analysis, obtain the matching original CRISM `.img` dataset and place it in the `data/crism/` directory alongside its corresponding `.hdr` file.

## 7. Working Principle

1. Load the CRISM hyperspectral observation.
2. Read image information and wavelength metadata.
3. Generate surface visualisations.
4. Select a pixel and extract its spectral profile.
5. Compare the observed spectrum with reference spectra.
6. Calculate spectral similarity using the SAM algorithm.
7. Display the analysis through the Streamlit dashboard.

## 8. Spectral Angle Mapper (SAM)

The Spectral Angle Mapper measures the angular similarity between two spectral vectors.

**Formula:**

α = cos⁻¹ [(A · B) / (||A|| × ||B||)]

Where:
- A represents the observed spectral vector.
- B represents the reference spectral vector.
- α represents the spectral angle between the two vectors.

A smaller spectral angle indicates greater similarity between the two spectra. However, spectral similarity alone does not confirm mineral identity.

**Important Note:** The current mineral reference CSV contains illustrative synthetic values. Therefore, the current comparison is experimental and should not be treated as scientifically validated mineral identification.

## 9. Project Structure

```text
PLANETMINER-GITHUB/
│
├── app.py
├── README.md
├── requirements.txt
├── .gitignore
├── .gitattributes
│
├── assets/
│   └── 2k_mars.jpg
│
├── data/
│   ├── mineral_spectra.csv
│   └── crism/
│       ├── frt0001cab0_07_if163j_mtr3.hdr
│       └── [CRISM .img file - downloaded separately]
│
└── src/
    ├── main.py
    ├── mineral_analysis.py
    ├── read_crism.py
    ├── plot_spectrum.py
    ├── prepare_spectra.py
    └── sam_analysis.py
```

*Note: The `.img` file is intentionally excluded from GitHub because of its large size. The original local dataset is retained separately.*

## 10. Installation and Execution

### Prerequisites

- Python 3.10 or later
- Git
- Visual Studio Code (recommended)

### Step 1: Clone the repository

```bash
git clone https://github.com/meimei-bot/PLANETMINER-GITHUB.git
cd PLANETMINER-GITHUB
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

### Step 3: Activate the environment

**Windows:**

```bash
.venv\Scripts\activate
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Run the application

```bash
streamlit run app.py
```

The application will open in your default web browser.

**Dataset requirement:** Complete hyperspectral analysis requires the matching CRISM `.img` file and its `.hdr` metadata file in `data/crism/`. Some dashboard features may work without the original dataset, depending on their data requirements.

## 11. Current Limitations

- The mineral reference spectra are illustrative synthetic values.
- SAM provides spectral similarity, not confirmed mineral identification.
- The current prototype does not include a trained AI classifier.
- Uncertainty estimation and scientifically validated mineral mapping are future developments.
- The 3D Mars globe uses a surface texture for visualisation.

## 12. Future Scope

- Integration of validated mineral reference libraries.
- Advanced hyperspectral preprocessing.
- Uncertainty-aware mineral analysis.
- Machine-learning-based mineral classification.
- Mineral distribution mapping.
- Spectral unmixing.
- Integration of additional planetary datasets.
- Cloud-based deployment.

## 13. Potential Applications

- Planetary science research.
- Mars surface data exploration.
- Hyperspectral image analysis education.
- Geological research and mineral studies.
- Space technology research and development.

## 14. Conclusion

PlanetMiner AI demonstrates an interactive approach to exploring Martian hyperspectral observations. By combining CRISM data visualisation, pixel-level spectral extraction and experimental spectral similarity analysis, the prototype provides a foundation for future intelligent planetary mineral exploration systems.

---

**Project Name:** PlanetMiner AI  
**Domain:** Space Technology  
**Application Type:** Software-Based Prototype  
**GitHub Repository:** https://github.com/meimei-bot/PLANETMINER-GITHUB