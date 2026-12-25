
from PIL import Image
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

try:
    import spectral as spy
    HAS_SPECTRAL = True
except ImportError:
    HAS_SPECTRAL = False


# ============================================================
# PLANETMINER AI - CONFIGURATION
# ============================================================

ROOT = Path(__file__).parent

CRISM_DIR = ROOT / "data" / "crism"
DATA_DIR = ROOT / "data"

HDR_FILE = CRISM_DIR / "frt0001cab0_07_if163j_mtr3.hdr"
IMG_FILE = CRISM_DIR / "frt0001cab0_07_if163j_mtr3.img"

GRAY_IMAGE = CRISM_DIR / "mars_preview.png"
FALSE_IMAGE = CRISM_DIR / "mars_false_color.png"

PIXEL_CSV = CRISM_DIR / "mars_pixel_spectrum.csv"
REFERENCE_CSV = DATA_DIR / "mineral_spectra.csv"

MARS_TEXTURE = ROOT / "assets" / "2k_mars.jpg"

st.set_page_config(
    page_title="PlanetMiner AI | Mars Intelligence",
    page_icon="🪐",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# PROFESSIONAL DESIGN
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

.stApp {
    background:
        radial-gradient(ellipse at 80% 0%, rgba(180,75,40,0.15), transparent 35%),
        linear-gradient(135deg, #090d16, #111827 55%, #0a0d14);
    color: #edf2f7;
    font-family: 'Inter', sans-serif;
}

[data-testid="stSidebar"] {
    background: #0b111d;
    border-right: 1px solid #273247;
}

h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: #f8fafc !important;
}

.hero {
    padding: 35px;
    border-radius: 18px;
    background: linear-gradient(120deg, #202b3d, #301c1b 90%);
    border: 1px solid #75412f;
    margin-bottom: 25px;
}

.eyebrow {
    color: #f19a65;
    font-size: 12px;
    letter-spacing: 3px;
    font-weight: 700;
}

.hero h1 {
    font-size: 43px;
    margin: 10px 0;
}

.hero p {
    color: #cbd5e1;
    max-width: 850px;
    line-height: 1.7;
}

.panel {
    background: rgba(22,31,47,0.88);
    border: 1px solid #2c3a50;
    border-radius: 14px;
    padding: 20px;
    margin-bottom: 15px;
}

.panel-title {
    color: #f5a16e;
    font-size: 16px;
    font-weight: 700;
    margin-bottom: 10px;
}

.small-text {
    color: #aab7ca;
    font-size: 13px;
    line-height: 1.7;
}

.kpi {
    background: #172235;
    border: 1px solid #35445c;
    border-top: 3px solid #d97750;
    border-radius: 12px;
    padding: 18px;
}

.kpi-label {
    color: #9caec4;
    font-size: 11px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}

.kpi-value {
    font-size: 28px;
    font-weight: 800;
    color: #ffffff;
    margin-top: 8px;
}

.status {
    display: inline-block;
    background: #173d32;
    color: #72e0b1;
    border: 1px solid #28664f;
    border-radius: 20px;
    padding: 5px 12px;
    font-size: 11px;
    margin-right: 6px;
}

.planned {
    background: #44351c;
    color: #f8cb75;
    border: 1px solid #765a2b;
}

div[data-testid="stMetric"] {
    background: #172235;
    border: 1px solid #35445c;
    padding: 15px;
    border-radius: 12px;
}

.stButton button {
    background: #c75e3d;
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 700;
}

.stButton button:hover {
    background: #e07850;
    color: white;
}

hr {
    border-color: #29364a;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# DATA LOADING
# ============================================================

@st.cache_resource
def load_crism():

    if not HAS_SPECTRAL:
        return None, "Install spectral using: pip install spectral"

    if not HDR_FILE.exists():
        return None, f"CRISM header not found: {HDR_FILE}"

    try:
        image = spy.open_image(str(HDR_FILE))
        return image, None

    except Exception as e:
        return None, str(e)


@st.cache_data
def load_reference():

    if not REFERENCE_CSV.exists():
        return None

    return pd.read_csv(REFERENCE_CSV)


def get_wavelengths(image):

    try:
        return np.asarray(image.bands.centers, dtype=float)

    except Exception:
        return np.arange(image.shape[2], dtype=float)


def clean_spectrum(spectrum):

    spectrum = np.asarray(spectrum, dtype=float).copy()

    invalid = (
        ~np.isfinite(spectrum)
        | np.isclose(spectrum, 65535)
        | np.isclose(spectrum, -9999)
        | (spectrum < 0)
    )

    spectrum[invalid] = np.nan

    return spectrum


def calculate_sam(a, b):

    mask = np.isfinite(a) & np.isfinite(b)

    if mask.sum() < 5:
        return None

    a = a[mask]
    b = b[mask]

    denominator = np.linalg.norm(a) * np.linalg.norm(b)

    if denominator == 0:
        return None

    cosine = np.clip(
        np.dot(a, b) / denominator,
        -1,
        1
    )

    return float(np.degrees(np.arccos(cosine)))


def get_match_category(angle):

    if angle is None:
        return "Insufficient Data", "No reliable comparison"

    if angle <= 5:
        return "Very Close Match", "Strong spectral similarity"

    elif angle <= 10:
        return "Close Match", "Good spectral similarity"

    elif angle <= 20:
        return "Moderate Match", "Partial spectral similarity"

    else:
        return "Weak Match", "Low spectral similarity"


def create_chart(fig, title, x_title, y_title):

    fig.update_layout(
        title=title,
        template="plotly_dark",
        paper_bgcolor="rgba(22,31,47,0.0)",
        plot_bgcolor="rgba(10,15,24,0.5)",
        font=dict(family="Inter", color="#dce5f1"),
        xaxis_title=x_title,
        yaxis_title=y_title,
        margin=dict(l=45, r=25, t=60, b=45),
        legend=dict(bgcolor="rgba(0,0,0,0)")
    )

    return fig


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("## 🪐 PLANETMINER AI")
    st.caption("MARS HYPERSPECTRAL INTELLIGENCE")
    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Mission Overview",
            "3D Mars Explorer",
            "Mars Surface Explorer",
            "Hyperspectral Analysis",
            "Pixel Explorer",
            "Methodology",
            "Future Development"
        ]
    )

    st.divider()

    st.markdown("### SYSTEM STATUS")

    st.caption("🟢 Application interface")

    st.caption(
        "🟢 CRISM data connection"
        if HDR_FILE.exists()
        else "🟠 CRISM data unavailable"
    )

    st.caption(
        "🟢 Reference CSV"
        if REFERENCE_CSV.exists()
        else "🟠 Reference CSV unavailable"
    )

    st.divider()
    st.caption("ROUND 1 PROTOTYPE | 2026")


# ============================================================
# PAGE 1 - MISSION OVERVIEW
# ============================================================

if page == "Mission Overview":

    st.markdown("""
    <div class="hero">
        <div class="eyebrow">
        NASA MARS RECONNAISSANCE ORBITER // CRISM
        </div>

        <h1>PLANETMINER AI</h1>

        <p>
        An uncertainty-aware hyperspectral mineral identification
        and mapping platform for planetary exploration.

        Explore Martian spectral signatures using real orbital
        observations and intelligent spectral comparison.
        </p>

        <span class="status">CRISM DATA INGESTION</span>
        <span class="status">SPECTRAL ANALYSIS</span>
        <span class="status planned">AI ROADMAP</span>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)

    metrics = [
        ("SPATIAL ROWS", "587"),
        ("SPATIAL COLUMNS", "725"),
        ("SPECTRAL BANDS", "489"),
        ("TOTAL PIXELS", "425,575")
    ]

    for col, (label, value) in zip(
        [c1, c2, c3, c4],
        metrics
    ):

        with col:

            st.markdown(f"""
            <div class="kpi">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")

    st.subheader("Project Snapshot")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("PLANET", "MARS")

    with col2:
        st.metric("DATA SOURCE", "NASA CRISM")

    with col3:
        st.metric("ANALYSIS", "HYPERSPECTRAL")

    with col4:
        st.metric("TECHNIQUE", "SAM")

    st.write("")

    left, right = st.columns(2)

    with left:

        st.markdown("""
        <div class="panel">
            <div class="panel-title">MISSION OBJECTIVE</div>
            <div class="small-text">
            PlanetMiner AI aims to analyze hyperspectral observations
            from Mars to identify mineral-related spectral patterns,
            recognize uncertain signatures and support future
            planetary exploration decisions.
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="panel">
            <div class="panel-title">COMPLETED PROTOTYPE</div>
            <div class="small-text">
            • Real CRISM hyperspectral data reading<br>
            • Mars surface visualization<br>
            • Pixel-level spectrum extraction<br>
            • Reference spectrum interpolation<br>
            • Experimental SAM comparison<br>
            • Interactive 3D Mars visualization
            </div>
        </div>
        """, unsafe_allow_html=True)

    with right:

        st.markdown("""
        <div class="panel">
            <div class="panel-title">DATA SOURCE</div>
            <div class="small-text">
            NASA Mars Reconnaissance Orbiter (MRO)<br>
            Instrument: Compact Reconnaissance Imaging
            Spectrometer for Mars (CRISM)<br>
            Observation: Targeted hyperspectral data<br>
            Format: ENVI .HDR / .IMG
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="panel">
            <div class="panel-title">PROJECT VISION</div>
            <div class="small-text">
            Move beyond simple mineral matching towards
            uncertainty-aware mineral intelligence, unusual
            spectral pattern detection and spatial exploration
            prioritization.
            </div>
        </div>
        """, unsafe_allow_html=True)


# ============================================================
# PAGE 2 - 3D MARS EXPLORER
# ============================================================

elif page == "3D Mars Explorer":

    st.title("🪐 3D Mars Explorer")

    st.caption(
        "Explore the Red Planet in an interactive 3D environment."
    )

    texture_path = MARS_TEXTURE

    if not texture_path.exists():

        st.error(
            "Mars texture not found. Check assets/2k_mars.jpg"
        )

    else:

        texture = Image.open(texture_path).convert("RGB")
        texture = texture.resize((360, 180))

        texture_array = np.asarray(texture)

        height, width, _ = texture_array.shape

        n_lat = 90
        n_lon = 180

        latitudes = np.linspace(
            -np.pi / 2,
            np.pi / 2,
            n_lat
        )

        longitudes = np.linspace(
            0,
            2 * np.pi,
            n_lon
        )

        lon_grid, lat_grid = np.meshgrid(
            longitudes,
            latitudes
        )

        x = np.cos(lat_grid) * np.cos(lon_grid)
        y = np.cos(lat_grid) * np.sin(lon_grid)
        z = np.sin(lat_grid)

        texture_x = (
            lon_grid / (2 * np.pi) * (width - 1)
        ).astype(int)

        texture_y = (
            (0.5 - lat_grid / np.pi) * (height - 1)
        ).clip(0, height - 1).astype(int)

        sampled_colors = texture_array[
            texture_y,
            texture_x
        ]

        vertex_colors = [
            f"rgb({r},{g},{b})"
            for r, g, b in sampled_colors.reshape(-1, 3)
        ]

        ii, jj, kk = [], [], []

        for row_index in range(n_lat - 1):

            for col_index in range(n_lon - 1):

                p1 = row_index * n_lon + col_index
                p2 = p1 + 1
                p3 = p1 + n_lon
                p4 = p3 + 1

                ii.extend([p1, p1])
                jj.extend([p2, p4])
                kk.extend([p3, p3])

        fig_mars = go.Figure()

        fig_mars.add_trace(
            go.Mesh3d(
                x=x.flatten(),
                y=y.flatten(),
                z=z.flatten(),
                i=ii,
                j=jj,
                k=kk,
                vertexcolor=vertex_colors,
                flatshading=False,
                lighting=dict(
                    ambient=0.45,
                    diffuse=0.8,
                    specular=0.15,
                    roughness=0.9,
                    fresnel=0.1
                ),
                lightposition=dict(
                    x=2,
                    y=3,
                    z=4
                ),
                hoverinfo="skip",
                showscale=False,
                name="Mars Surface"
            )
        )

        landmarks = [
            {
                "name": "Olympus Mons",
                "lat": 18.65,
                "lon": 226.2
            },
            {
                "name": "Gale Crater",
                "lat": -5.4,
                "lon": 137.8
            },
            {
                "name": "Valles Marineris",
                "lat": -13.9,
                "lon": 296.0
            }
        ]

        marker_x = []
        marker_y = []
        marker_z = []

        for place in landmarks:

            lat = np.radians(place["lat"])
            lon = np.radians(place["lon"])

            marker_x.append(
                1.015 * np.cos(lat) * np.cos(lon)
            )

            marker_y.append(
                1.015 * np.cos(lat) * np.sin(lon)
            )

            marker_z.append(
                1.015 * np.sin(lat)
            )

        fig_mars.add_trace(
            go.Scatter3d(
                x=marker_x,
                y=marker_y,
                z=marker_z,
                mode="markers+text",
                text=[p["name"] for p in landmarks],
                textposition="top center",
                marker=dict(
                    size=5,
                    color="yellow"
                ),
                hovertemplate="%{text}<extra></extra>",
                name="Mars Landmarks"
            )
        )

        fig_mars.update_layout(
            height=650,
            paper_bgcolor="#090d16",
            margin=dict(l=0, r=0, t=20, b=0),
            scene=dict(
                bgcolor="#090d16",
                xaxis=dict(visible=False),
                yaxis=dict(visible=False),
                zaxis=dict(visible=False),
                aspectmode="cube",
                camera=dict(
                    eye=dict(x=1.7, y=1.7, z=1.1)
                )
            )
        )

        st.plotly_chart(
            fig_mars,
            use_container_width=True,
            config={
                "scrollZoom": True,
                "displayModeBar": True
            }
        )

        st.markdown("""
        <div class="panel">
            <div class="panel-title">ABOUT MARS</div>
            <div class="small-text">
            Mars is the fourth planet from the Sun and is commonly
            known as the Red Planet. Its surface contains diverse
            geological features and minerals that can be investigated
            using orbital hyperspectral observations.
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.subheader("Mars Geological Landmarks")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Olympus Mons", "Giant Volcano")
            st.caption("A massive shield volcano on Mars.")

        with col2:
            st.metric("Gale Crater", "Curiosity Rover")
            st.caption(
                "A region explored by NASA's Curiosity rover."
            )

        with col3:
            st.metric("Valles Marineris", "Canyon System")
            st.caption(
                "An enormous canyon system on Mars."
            )

        st.markdown("---")

        st.subheader("🚀 Mars Exploration Missions")

        mission_col1, mission_col2 = st.columns(2)

        with mission_col1:

            st.markdown("### Mars Reconnaissance Orbiter")

            st.write(
                "NASA's Mars Reconnaissance Orbiter (MRO) "
                "studies the Martian surface using scientific instruments."
            )

            st.info(
                "PlanetMiner AI uses CRISM hyperspectral data from MRO."
            )

        with mission_col2:

            st.markdown("### Curiosity Rover")

            st.write(
                "NASA's Curiosity rover explores Gale Crater "
                "and investigates the geology of Mars."
            )

            st.info(
                "Rover observations help scientists understand Mars."
            )


# ============================================================
# PAGE 3 - MARS SURFACE EXPLORER
# ============================================================

elif page == "Mars Surface Explorer":

    st.title("Mars Surface Explorer")

    st.caption(
        "Visual exploration of the real CRISM observation."
    )

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Grayscale Surface View")

        if GRAY_IMAGE.exists():

            st.image(
                str(GRAY_IMAGE),
                use_container_width=True
            )

        else:

            st.warning(f"Image not found: {GRAY_IMAGE}")

        st.caption(
            "Single-band grayscale visualization of the CRISM observation."
        )

    with col2:

        st.subheader("False-Colour Composite")

        if FALSE_IMAGE.exists():

            st.image(
                str(FALSE_IMAGE),
                use_container_width=True
            )

        else:

            st.warning(f"Image not found: {FALSE_IMAGE}")

        st.caption(
            "False-colour visualization using selected spectral bands. "
            "Colours are not literal surface colours or mineral identifications."
        )


# ============================================================
# PAGE 4 - HYPERSPECTRAL ANALYSIS
# ============================================================

elif page == "Hyperspectral Analysis":

    st.title("Hyperspectral Analysis")

    st.caption(
        "Observed CRISM spectra and experimental mineral comparison."
    )

    st.warning(
        "Scientific limitation: The current mineral reference CSV "
        "contains illustrative synthetic values. These comparisons "
        "demonstrate the method and do not confirm actual mineral identification."
    )

    image, error = load_crism()

    if error:

        st.error(error)

    else:

        wavelengths = get_wavelengths(image)

        spectrum = clean_spectrum(
            np.asarray(
                image.read_pixel(293, 362),
                dtype=float
            )
        )

        valid = (
            np.isfinite(wavelengths)
            & np.isfinite(spectrum)
        )

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=wavelengths[valid],
                y=spectrum[valid],
                mode="lines",
                name="Observed CRISM pixel",
                line=dict(
                    color="#38bdf8",
                    width=2.5
                )
            )
        )

        fig = create_chart(
            fig,
            "Observed CRISM Pixel Spectrum",
            "Wavelength (nm)",
            "Reflectance (I/F)"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # Reference mineral spectra

    st.divider()

    st.subheader("Reference Mineral Spectra")

    ref = load_reference()

    required = {
        "mineral",
        "wavelength",
        "reflectance"
    }

    if ref is None:

        st.warning(
            "Reference mineral CSV was not found."
        )

    elif not required.issubset(ref.columns):

        st.error(
            "Expected CSV columns: mineral, wavelength, reflectance."
        )

    else:

        fig_ref = go.Figure()

        for mineral in ref["mineral"].dropna().unique():

            group = ref[
                ref["mineral"] == mineral
            ].sort_values("wavelength")

            fig_ref.add_trace(
                go.Scatter(
                    x=group["wavelength"],
                    y=group["reflectance"],
                    mode="lines+markers",
                    name=str(mineral)
                )
            )

        fig_ref = create_chart(
            fig_ref,
            "Illustrative Reference Spectra",
            "Wavelength (nm)",
            "Reflectance"
        )

        st.plotly_chart(
            fig_ref,
            use_container_width=True
        )

    # SAM comparison

    st.divider()

    st.subheader("Spectral Angle Mapper Comparison")

    if error:

        st.info(
            "CRISM data is required for this comparison."
        )

    elif ref is not None and required.issubset(ref.columns):

        wavelengths = get_wavelengths(image)

        spectrum = clean_spectrum(
            np.asarray(
                image.read_pixel(293, 362),
                dtype=float
            )
        )

        scores = []

        for mineral in ref["mineral"].dropna().unique():

            group = ref[
                ref["mineral"] == mineral
            ].sort_values("wavelength")

            ref_wavelengths = group[
                "wavelength"
            ].to_numpy(dtype=float)

            ref_values = group[
                "reflectance"
            ].to_numpy(dtype=float)

            if len(ref_wavelengths) < 2:
                continue

            overlap = (
                (wavelengths >= ref_wavelengths.min())
                & (wavelengths <= ref_wavelengths.max())
                & np.isfinite(spectrum)
            )

            if overlap.sum() < 5:
                continue

            interpolated = np.interp(
                wavelengths[overlap],
                ref_wavelengths,
                ref_values
            )

            angle = calculate_sam(
                spectrum[overlap],
                interpolated
            )

            if angle is not None:

                category, explanation = get_match_category(angle)

                scores.append({
                    "Mineral (illustrative)": mineral,
                    "SAM Angle (degrees)": round(angle, 3),
                    "Match Category": category,
                    "Explanation": explanation
                })

        if scores:

            scores_df = pd.DataFrame(
                scores
            ).sort_values(
                "SAM Angle (degrees)"
            )

            best = scores_df.iloc[0]

            if best["SAM Angle (degrees)"] > 20:

                st.error(
                    "UNKNOWN SPECTRAL PATTERN: "
                    "No sufficiently similar reference spectrum was found."
                )

            else:

                st.success(
                    "A similar pattern was found in the available references."
                )

            st.subheader("Best Reference Match")

            with st.expander(
                "How does PlanetMiner AI interpret SAM angles?"
            ):

                st.markdown("""
                | SAM Angle | Interpretation |
                |---|---|
                | 0°–5° | Very close spectral similarity |
                | 5°–10° | Close spectral similarity |
                | 10°–20° | Moderate spectral similarity |
                | Above 20° | Weak spectral similarity |

                **Important:** These are experimental prototype thresholds.
                They are not scientifically validated mineral confidence scores.
                """)

            m1, m2, m3 = st.columns(3)

            with m1:

                st.metric(
                    "Closest Reference",
                    str(best["Mineral (illustrative)"])
                )

            with m2:

                st.metric(
                    "SAM Angle",
                    f"{best['SAM Angle (degrees)']}°"
                )

            with m3:

                st.metric(
                    "Match Category",
                    str(best["Match Category"])
                )

            if best["Match Category"] == "Weak Match":

                st.warning(
                    "No close match was found among the available "
                    "illustrative references. Further investigation is needed."
                )

            else:

                st.info(
                    str(best["Explanation"])
                )

            st.subheader("All Reference Comparisons")

            st.dataframe(
                scores_df,
                use_container_width=True,
                hide_index=True
            )

            fig_sam = go.Figure(
                go.Bar(
                    x=scores_df["SAM Angle (degrees)"],
                    y=scores_df["Mineral (illustrative)"],
                    orientation="h",
                    marker_color="#d97750"
                )
            )

            fig_sam = create_chart(
                fig_sam,
                "Experimental SAM Similarity",
                "Spectral Angle (degrees)",
                "Illustrative Reference"
            )

            st.plotly_chart(
                fig_sam,
                use_container_width=True
            )

            st.caption(
                "Lower SAM angles indicate greater spectral similarity. "
                "These are prototype screening thresholds, not validated "
                "confidence scores. Synthetic references cannot confirm "
                "actual mineral identities."
            )

        else:

            st.warning(
                "Insufficient overlapping valid spectral bands."
            )

    else:

        st.warning(
            "Reference mineral data is unavailable or has invalid columns."
        )


# ============================================================
# PAGE 5 - INTERACTIVE PIXEL EXPLORER
# ============================================================

elif page == "Pixel Explorer":

    st.title("Interactive Pixel Explorer")

    st.caption(
        "Inspect individual pixels from the real CRISM hyperspectral cube."
    )

    image, error = load_crism()

    if error:

        st.error(error)

    else:

        rows, cols, bands = image.shape

        wavelengths = get_wavelengths(image)

        a, b = st.columns(2)

        with a:

            row = st.number_input(
                "Select pixel row",
                min_value=0,
                max_value=rows - 1,
                value=min(293, rows - 1)
            )

        with b:

            col = st.number_input(
                "Select pixel column",
                min_value=0,
                max_value=cols - 1,
                value=min(362, cols - 1)
            )

        if st.button("ANALYZE SELECTED PIXEL"):

            raw = np.asarray(
                image.read_pixel(
                    int(row),
                    int(col)
                ),
                dtype=float
            )

            spectrum = clean_spectrum(raw)

            valid = (
                np.isfinite(spectrum)
                & np.isfinite(wavelengths)
            )

            if valid.sum() < 5:

                st.warning(
                    "This pixel contains insufficient valid data."
                )

            else:

                st.success(
                    f"Pixel ({row}, {col}) extracted successfully."
                )

                fig = go.Figure()

                fig.add_trace(
                    go.Scatter(
                        x=wavelengths[valid],
                        y=spectrum[valid],
                        mode="lines",
                        name="Selected pixel",
                        line=dict(
                            color="#38bdf8",
                            width=2.5
                        )
                    )
                )

                fig = create_chart(
                    fig,
                    f"CRISM Spectrum — Pixel ({row}, {col})",
                    "Wavelength (nm)",
                    "Reflectance (I/F)"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                m1, m2, m3 = st.columns(3)

                m1.metric(
                    "Valid Bands",
                    int(valid.sum())
                )

                m2.metric(
                    "Mean Reflectance",
                    f"{np.nanmean(spectrum):.4f}"
                )

                m3.metric(
                    "Maximum Reflectance",
                    f"{np.nanmax(spectrum):.4f}"
                )


# ============================================================
# PAGE 6 - METHODOLOGY
# ============================================================

elif page == "Methodology":

    st.title("Research Methodology")

    st.caption(
        "How PlanetMiner AI processes planetary hyperspectral data."
    )

    steps = [

        (
            "01",
            "CRISM Data Ingestion",
            "Read the real hyperspectral observation from the ENVI image and header files."
        ),

        (
            "02",
            "Data Quality Handling",
            "Identify invalid and no-data values before spectral analysis."
        ),

        (
            "03",
            "Surface Visualization",
            "Generate grayscale and false-colour views for spatial understanding."
        ),

        (
            "04",
            "Pixel Spectrum Extraction",
            "Extract spectral measurements from selected spatial coordinates."
        ),

        (
            "05",
            "Reference Preparation",
            "Interpolate reference mineral curves onto the overlapping CRISM wavelength grid."
        ),

        (
            "06",
            "Spectral Comparison",
            "Use Spectral Angle Mapper to compare observed and reference spectral shapes."
        )
    ]

    for number, title, description in steps:

        st.markdown(f"""
        <div class="panel">
            <div class="panel-title">
                {number} // {title}
            </div>
            <div class="small-text">
                {description}
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.subheader("Spectral Angle Mapper")

    st.latex(
        r"\alpha = \cos^{-1}\left("
        r"\frac{\mathbf{t}\cdot\mathbf{r}}"
        r"{\|\mathbf{t}\|\|\mathbf{r}\|}"
        r"\right)"
    )

    st.markdown("""
    **Technology Stack**

    - Python
    - NumPy and Pandas
    - Spectral Python
    - Plotly
    - Streamlit
    """)


# ============================================================
# PAGE 7 - FUTURE DEVELOPMENT
# ============================================================

elif page == "Future Development":

    st.title("Future Development")

    st.caption(
        "Planned research milestones beyond the current prototype."
    )

    roadmap = [

        (
            "Verified Mineral Libraries",
            "Integrate scientifically validated USGS, RELAB and CRISM spectral libraries."
        ),

        (
            "AI Mineral Classification",
            "Develop machine-learning models for mineral classification."
        ),

        (
            "Uncertainty Estimation",
            "Estimate confidence and uncertainty in mineral predictions."
        ),

        (
            "Unknown Pattern Detection",
            "Identify unusual spectral signatures that do not match known references."
        ),

        (
            "Spatial Mineral Mapping",
            "Generate mineral distribution maps across complete CRISM scenes."
        ),

        (
            "Exploration Prioritization",
            "Rank scientifically interesting regions for further investigation."
        )
    ]

    for i in range(0, len(roadmap), 2):

        c1, c2 = st.columns(2)

        for col, (title, description) in zip(
            [c1, c2],
            roadmap[i:i+2]
        ):

            with col:

                with st.container(border=True):

                    st.markdown(
                        '<span class="status planned">PLANNED</span>',
                        unsafe_allow_html=True
                    )

                    st.markdown(
                        f"""
                        <div class="panel-title" style="margin-top:12px;">
                            {title}
                        </div>

                        <div class="small-text">
                            {description}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.markdown(
    """
    <div style="
        text-align:center;
        padding:25px;
        color:#8291a7;
        background:#111827;
        border:1px solid #29364a;
        border-radius:14px;
    ">
        <h3 style="color:#e28b62;">
            PLANETMINER AI
        </h3>
        <p>Mars Hyperspectral Mineral Intelligence</p>
        <small>NASA MRO / CRISM | Hackathon Prototype</small>
    </div>
    """,
    unsafe_allow_html=True
)
