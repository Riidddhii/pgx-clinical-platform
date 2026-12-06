from pathlib import Path
import streamlit as st
import pandas as pd

# ------------------------------------------------------------
# PGx Clinical Data Validation & Risk Stratification Platform
# UI refresh: visual styling only; existing data/QC scope retained.
# This prototype does NOT make medication recommendations.
# ------------------------------------------------------------

st.set_page_config(
    page_title="PGx Clinical Platform",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded",
)

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "Data"

# ----------------------------- Styling -----------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #F4F7FB; }
header[data-testid="stHeader"] { background: rgba(244,247,251,.92); }
.block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1450px; }
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #142D4E 0%, #193B5B 100%);
    border-right: 1px solid #244966;
}
section[data-testid="stSidebar"] * { color: #F4F8FC !important; }
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {
    background: rgba(255,255,255,.08);
    border: 1px dashed rgba(255,255,255,.42);
    border-radius: 12px;
}
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button {
    color: #142D4E !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: rgba(255,255,255,.055);
    padding: 9px 12px;
    border-radius: 9px;
    margin-bottom: 5px;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: rgba(255,255,255,.14);
}
.hero {
    background: linear-gradient(115deg, #142D4E 0%, #176B7A 100%);
    padding: 28px 32px;
    border-radius: 20px;
    color: white;
    margin-bottom: 24px;
    box-shadow: 0 10px 28px rgba(20,45,78,.13);
}
.hero h1 {
    color: white !important;
    font-family: 'Manrope', sans-serif;
    font-size: clamp(1.65rem, 3vw, 2.35rem);
    font-weight: 800;
    margin: 0 0 8px 0;
    line-height: 1.2;
}
.hero p { color: #DCEAF1; font-size: 1rem; margin: 0; }
.eyebrow {
    color: #B9E6E5;
    text-transform: uppercase;
    letter-spacing: .13em;
    font-size: .72rem;
    font-weight: 700;
    margin-bottom: 10px;
}
.section-title {
    color: #183653;
    font-family: 'Manrope', sans-serif;
    font-weight: 750;
    font-size: 1.22rem;
    margin: 1.2rem 0 .8rem 0;
}
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E3EAF1;
    border-radius: 15px;
    padding: 16px 18px;
    box-shadow: 0 3px 12px rgba(25,55,85,.045);
}
div[data-testid="stMetricLabel"] { color: #63788D; }
div[data-testid="stMetricValue"] { color: #173653; font-family: 'Manrope', sans-serif; }
div[data-testid="stMetricDelta"] { font-size: .78rem; }
div[data-testid="stDataFrame"], div[data-testid="stTable"] {
    border: 1px solid #E3EAF1;
    border-radius: 12px;
    overflow: hidden;
}
div[data-testid="stAlert"] { border-radius: 12px; }
.stButton button, .stDownloadButton button {
    border-radius: 10px;
    font-weight: 600;
}
.stButton button[kind="primary"] {
    background: #167D91;
    border-color: #167D91;
}
hr { border-color: #E1E8EF; }
.small-muted { color: #6C8194; font-size: .86rem; }
</style>
""", unsafe_allow_html=True)


# ----------------------------- Data helpers -----------------------------
@st.cache_data
def read_csv_file(file_or_path):
    return pd.read_csv(file_or_path)


def find_local_csv(filename):
    path = DATA_DIR / filename
    return path if path.exists() else None


def load_dataset(filename, upload_label):
    """Prefer a local project CSV; otherwise let the user upload it."""
    local_path = find_local_csv(filename)
    uploaded = st.sidebar.file_uploader(
        upload_label, type=["csv"], key=filename
    )
    try:
        if uploaded is not None:
            return read_csv_file(uploaded), "Uploaded file"
        if local_path is not None:
            return read_csv_file(local_path), f"Project file: Data/{filename}"
    except Exception as exc:
        st.sidebar.error(f"Could not read {filename}: {exc}")
    return None, "Not loaded"


def section_heading(title, subtitle=None):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.caption(subtitle)


def status_line(label, source, loaded):
    icon = "🟢" if loaded else "🟠"
    state = "Loaded" if loaded else "Awaiting file"
    st.markdown(
        f"""
        <div style="display:flex;justify-content:space-between;align-items:center;
                    background:white;border:1px solid #E3EAF1;border-radius:11px;
                    padding:12px 15px;margin:7px 0;">
          <div><b style="color:#203E59">{label}</b>
          <div style="font-size:.78rem;color:#718397">{source}</div></div>
          <div style="font-size:.83rem;font-weight:700;color:#36566D">{icon} {state}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ----------------------------- Sidebar -----------------------------
with st.sidebar:
    st.markdown(
        """
        <div style="padding:8px 4px 18px 4px;">
          <div style="font-size:2rem;">🧬</div>
          <div style="font-family:Manrope,sans-serif;font-size:1.15rem;
                      font-weight:800;line-height:1.25;color:white;">
            PGx Clinical<br>Intelligence
          </div>
          <div style="font-size:.73rem;color:#BBD0DF;margin-top:6px;">
            RESEARCH & DATA VALIDATION
          </div>
        </div>
        <hr style="border-color:#36546E;">
        """,
        unsafe_allow_html=True,
    )
    st.markdown("**DATA MANAGEMENT**")
    phenotypes, phenotype_source = load_dataset(
        "patient_phenotypes_full.csv", "Patient phenotype data (CSV)"
    )
    qc_report, qc_source = load_dataset("qc_report.csv", "Quality-control report (CSV)")
    sample_status, status_source = load_dataset(
        "qc_sample_status.csv", "Sample-level QC status (CSV)"
    )

    st.markdown("---")
    st.markdown("**WORKSPACE**")
    page = st.radio(
        "Navigate",
        [
            "Overview",
            "Patient phenotype data",
            "Quality-control report",
            "Sample-level QC status",
            "About this prototype",
        ],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.caption("MSc Bioinformatics research prototype")


# ----------------------------- Main header -----------------------------
st.markdown(
    """
    <div class="hero">
      <div class="eyebrow">Pharmacogenomics • Clinical data quality</div>
      <h1>Pharmacogenomic Data &<br>Clinical Validation Platform</h1>
      <p>Explore South Asian cohort phenotype records and precomputed quality-control outputs.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ----------------------------- Overview -----------------------------
if page == "Overview":
    section_heading("Workspace overview", "A snapshot of the datasets currently available in this session.")

    if phenotypes is None:
        st.warning(
            "The phenotype dataset has not been loaded. Upload "
            "patient_phenotypes_full.csv in the sidebar, or place it in the Data folder."
        )
    else:
        required = {
            "sample_id", "CYP2C9_diplotype", "CYP2C9_phenotype",
            "CYP2C19_diplotype", "CYP2C19_phenotype",
            "SLC22A1_reduced_alleles", "SLC22A1_status", "population",
        }
        missing = sorted(required - set(phenotypes.columns))
        if missing:
            st.error("The phenotype file is missing expected columns: " + ", ".join(missing))
        else:
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Phenotype records", f"{len(phenotypes):,}")
            c2.metric("Unique samples", f"{phenotypes['sample_id'].nunique():,}")
            c3.metric("Populations", f"{phenotypes['population'].nunique():,}")
            c4.metric("Duplicate sample IDs", f"{phenotypes['sample_id'].duplicated().sum():,}")

            section_heading("Phenotype distribution", "Counts calculated from the loaded phenotype CSV.")
            left, right = st.columns(2)
            with left:
                st.markdown("**CYP2C9 phenotype**")
                st.bar_chart(phenotypes["CYP2C9_phenotype"].value_counts(dropna=False))
            with right:
                st.markdown("**CYP2C19 phenotype**")
                st.bar_chart(phenotypes["CYP2C19_phenotype"].value_counts(dropna=False))

            section_heading("Samples by population")
            st.bar_chart(phenotypes["population"].value_counts(dropna=False))

    section_heading("Dataset availability", "Data sources detected by the application.")
    status_line("Patient phenotype dataset", phenotype_source, phenotypes is not None)
    status_line("Quality-control report", qc_source, qc_report is not None)
    status_line("Sample-level QC status", status_source, sample_status is not None)


# ----------------------------- Phenotype records -----------------------------
elif page == "Patient phenotype data":
    section_heading("Patient / sample phenotype records", "Search and filter the supplied phenotype dataset.")
    if phenotypes is None:
        st.info("Upload patient_phenotypes_full.csv using the sidebar.")
    else:
        st.caption(f"{len(phenotypes):,} rows  •  {len(phenotypes.columns)} columns")
        view = phenotypes.copy()
        filters = st.columns(3)

        if "population" in view.columns:
            populations = sorted(view["population"].dropna().astype(str).unique())
            selected_pop = filters[0].selectbox("Population", ["All"] + populations)
            if selected_pop != "All":
                view = view[view["population"].astype(str) == selected_pop]

        if "CYP2C9_phenotype" in view.columns:
            vals = sorted(view["CYP2C9_phenotype"].dropna().astype(str).unique())
            selected_c9 = filters[1].selectbox("CYP2C9 phenotype", ["All"] + vals)
            if selected_c9 != "All":
                view = view[view["CYP2C9_phenotype"].astype(str) == selected_c9]

        if "CYP2C19_phenotype" in view.columns:
            vals = sorted(view["CYP2C19_phenotype"].dropna().astype(str).unique())
            selected_c19 = filters[2].selectbox("CYP2C19 phenotype", ["All"] + vals)
            if selected_c19 != "All":
                view = view[view["CYP2C19_phenotype"].astype(str) == selected_c19]

        search_id = st.text_input("Search sample ID", placeholder="Enter a sample ID…").strip()
        if search_id and "sample_id" in view.columns:
            view = view[view["sample_id"].astype(str).str.contains(search_id, case=False, na=False)]

        st.markdown(f"**{len(view):,} matching records**")
        st.dataframe(view, use_container_width=True, hide_index=True)

        st.download_button(
            "⬇ Download filtered phenotype records",
            data=view.to_csv(index=False).encode("utf-8"),
            file_name="filtered_patient_phenotypes.csv",
            mime="text/csv",
            type="primary",
        )


# ----------------------------- QC report -----------------------------
elif page == "Quality-control report":
    section_heading("File-level quality-control report", "Review the precomputed QC checks supplied to the platform.")
    if qc_report is None:
        st.info("Upload qc_report.csv using the sidebar.")
    else:
        if "status" in qc_report.columns:
            status_counts = qc_report["status"].astype(str).str.lower().value_counts()
            c1, c2, c3 = st.columns(3)
            c1.metric("Passed checks", int(status_counts.get("pass", 0)))
            c2.metric("Failed checks", int(status_counts.get("fail", 0)))
            c3.metric("Flagged checks", int(status_counts.get("flag", 0)))
            section_heading("Checks by status")
            st.bar_chart(status_counts)

            failed = qc_report[qc_report["status"].astype(str).str.lower() != "pass"]
            section_heading("Checks requiring review")
            if failed.empty:
                st.success("No non-pass checks are recorded in this report.")
            else:
                st.dataframe(failed, use_container_width=True, hide_index=True)

        section_heading("Complete QC report")
        st.dataframe(qc_report, use_container_width=True, hide_index=True)


# ----------------------------- Sample QC -----------------------------
elif page == "Sample-level QC status":
    section_heading("Sample-level quality-control status", "Filter QC records by status, gene, or sample identifier.")
    if sample_status is None:
        st.info("Upload qc_sample_status.csv using the sidebar.")
    else:
        view = sample_status.copy()
        col1, col2 = st.columns(2)
        if "status" in view.columns:
            status_options = ["All"] + sorted(view["status"].dropna().astype(str).unique())
            selected_status = col1.selectbox("Filter by status", status_options)
            if selected_status != "All":
                view = view[view["status"].astype(str) == selected_status]

        if "gene" in view.columns:
            gene_options = ["All"] + sorted(view["gene"].dropna().astype(str).unique())
            selected_gene = col2.selectbox("Filter by gene", gene_options)
            if selected_gene != "All":
                view = view[view["gene"].astype(str) == selected_gene]

        if "sample_id" in view.columns:
            sample_search = st.text_input("Find sample", placeholder="Enter a sample ID…",
                                          key="qc_sample_search").strip()
            if sample_search:
                view = view[view["sample_id"].astype(str).str.contains(
                    sample_search, case=False, na=False
                )]

        st.markdown(f"**{len(view):,} matching QC records**")
        st.dataframe(view, use_container_width=True, hide_index=True)

        if "status" in sample_status.columns:
            section_heading("Overall status counts in supplied file")
            st.bar_chart(sample_status["status"].value_counts())


# ----------------------------- About -----------------------------
else:
    section_heading("About this prototype", "Scope, data sources, and current limitations.")
    st.markdown("""
    This research prototype displays the supplied phenotype and quality-control CSV files.

    **Currently included**
    - CSV loading from the `Data` folder or sidebar uploads
    - Dataset overview and phenotype summaries
    - Search and filtering of sample records
    - Display of supplied file-level and sample-level QC results
    - CSV export of filtered phenotype records

    **Not implemented in this version**
    - Re-running the original genotype QC pipeline
    - AI-based data-quality explanations
    - Variant-to-phenotype recalculation
    - CPIC guideline matching or medication recommendations
    - Clinical decision support
    """)
    st.warning(
        "Research-use prototype only. It is not a diagnostic tool and must not "
        "be used to make treatment decisions."
    )

st.markdown(
    """
    <div style="border-top:1px solid #E1E8EF;margin-top:35px;padding-top:14px;
                color:#8293A3;font-size:.76rem;text-align:center;">
      PGx Clinical Intelligence • MSc Bioinformatics Research Prototype
    </div>
    """,
    unsafe_allow_html=True,
)
