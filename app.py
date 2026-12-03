from pathlib import Path
import streamlit as st
import pandas as pd

# ------------------------------------------------------------
# PGx Clinical Data Validation & Risk Stratification Platform
# Starter application: data viewing + QC reporting only.
# This version does NOT make medication recommendations.
# ------------------------------------------------------------

st.set_page_config(
    page_title="PGx Clinical Platform",
    page_icon="🧬",
    layout="wide",
)

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "Data"

st.title("🧬 Pharmacogenomic Data & Clinical Validation Platform")
st.caption(
    "Research dashboard for South Asian cohort phenotype data and "
    "precomputed quality-control outputs."
)

@st.cache_data
def read_csv_file(file_or_path):
    return pd.read_csv(file_or_path)

def find_local_csv(filename):
    path = DATA_DIR / filename
    return path if path.exists() else None

def load_dataset(filename, upload_label):
    """Prefer a local project CSV; otherwise let the user upload it."""
    local_path = find_local_csv(filename)
    uploaded = st.sidebar.file_uploader(upload_label, type=["csv"], key=filename)
    try:
        if uploaded is not None:
            return read_csv_file(uploaded), "Uploaded file"
        if local_path is not None:
            return read_csv_file(local_path), f"Project file: Data/{filename}"
    except Exception as exc:
        st.error(f"Could not read {filename}: {exc}")
    return None, "Not loaded"

phenotypes, phenotype_source = load_dataset(
    "patient_phenotypes_full.csv",
    "Upload patient_phenotypes_full.csv",
)
qc_report, qc_source = load_dataset(
    "qc_report.csv",
    "Upload qc_report.csv",
)
sample_status, status_source = load_dataset(
    "qc_sample_status.csv",
    "Upload qc_sample_status.csv",
)

st.sidebar.header("Navigation")
page = st.sidebar.radio(
    "Choose a section",
    [
        "Overview",
        "Patient phenotype data",
        "Quality-control report",
        "Sample-level QC status",
        "About this prototype",
    ],
)

# -------------------------- Overview --------------------------
if page == "Overview":
    st.subheader("Project overview")
    if phenotypes is None:
        st.warning(
            "Phenotype data has not been loaded. Put the supplied CSV files "
            "inside the Data folder, or upload them using the sidebar."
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
            c1.metric("Records", f"{len(phenotypes):,}")
            c2.metric("Unique sample IDs", f"{phenotypes['sample_id'].nunique():,}")
            c3.metric("Populations", f"{phenotypes['population'].nunique():,}")
            c4.metric("Duplicate sample IDs", f"{phenotypes['sample_id'].duplicated().sum():,}")

            st.markdown("#### Phenotype distribution")
            left, right = st.columns(2)
            with left:
                st.write("**CYP2C9 phenotype**")
                st.bar_chart(phenotypes["CYP2C9_phenotype"].value_counts(dropna=False))
            with right:
                st.write("**CYP2C19 phenotype**")
                st.bar_chart(phenotypes["CYP2C19_phenotype"].value_counts(dropna=False))

            st.write("**Samples by population**")
            st.bar_chart(phenotypes["population"].value_counts(dropna=False))

    st.markdown("#### Dataset loading status")
    st.write(f"Phenotype dataset: {phenotype_source}")
    st.write(f"QC report: {qc_source}")
    st.write(f"Sample status: {status_source}")

# -------------------- Patient phenotype data -----------------
elif page == "Patient phenotype data":
    st.subheader("Patient / sample phenotype records")
    if phenotypes is None:
        st.info("Load patient_phenotypes_full.csv from the sidebar.")
    else:
        st.caption(f"{len(phenotypes):,} rows × {len(phenotypes.columns)} columns")
        filters = st.columns(3)
        view = phenotypes.copy()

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

        search_id = st.text_input("Search sample ID").strip()
        if search_id and "sample_id" in view.columns:
            view = view[view["sample_id"].astype(str).str.contains(search_id, case=False, na=False)]

        st.write(f"Showing {len(view):,} records")
        st.dataframe(view, use_container_width=True, hide_index=True)

        csv_bytes = view.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download filtered phenotype records",
            data=csv_bytes,
            file_name="filtered_patient_phenotypes.csv",
            mime="text/csv",
        )

# ------------------------- QC report --------------------------
elif page == "Quality-control report":
    st.subheader("File-level quality-control report")
    if qc_report is None:
        st.info("Load qc_report.csv from the sidebar.")
    else:
        st.dataframe(qc_report, use_container_width=True, hide_index=True)
        if "status" in qc_report.columns:
            status_counts = qc_report["status"].astype(str).str.lower().value_counts()
            c1, c2, c3 = st.columns(3)
            c1.metric("Passed checks", int(status_counts.get("pass", 0)))
            c2.metric("Failed checks", int(status_counts.get("fail", 0)))
            c3.metric("Flagged checks", int(status_counts.get("flag", 0)))

            st.markdown("#### Checks by status")
            st.bar_chart(status_counts)

        if "status" in qc_report.columns:
            failed = qc_report[qc_report["status"].astype(str).str.lower() != "pass"]
            st.markdown("#### Checks requiring review")
            if failed.empty:
                st.success("No non-pass checks are recorded in this report.")
            else:
                st.dataframe(failed, use_container_width=True, hide_index=True)

# --------------------- Sample-level QC status ----------------
elif page == "Sample-level QC status":
    st.subheader("Sample-level quality-control status")
    if sample_status is None:
        st.info("Load qc_sample_status.csv from the sidebar.")
    else:
        view = sample_status.copy()
        if "status" in view.columns:
            status_options = ["All"] + sorted(view["status"].dropna().astype(str).unique())
            selected_status = st.selectbox("Filter status", status_options)
            if selected_status != "All":
                view = view[view["status"].astype(str) == selected_status]

        if "gene" in view.columns:
            gene_options = ["All"] + sorted(view["gene"].dropna().astype(str).unique())
            selected_gene = st.selectbox("Filter gene", gene_options)
            if selected_gene != "All":
                view = view[view["gene"].astype(str) == selected_gene]

        if "sample_id" in view.columns:
            sample_search = st.text_input("Find sample", key="qc_sample_search").strip()
            if sample_search:
                view = view[view["sample_id"].astype(str).str.contains(
                    sample_search, case=False, na=False
                )]

        st.write(f"Showing {len(view):,} QC records")
        st.dataframe(view, use_container_width=True, hide_index=True)

        if "status" in sample_status.columns:
            st.markdown("#### Overall status counts in supplied file")
            st.bar_chart(sample_status["status"].value_counts())

# -------------------------- About -----------------------------
else:
    st.subheader("About this prototype")
    st.markdown(
        """
        This first version displays the supplied phenotype and QC CSV files.

        **Included now**
        - CSV loading from the `Data` folder or sidebar uploads
        - Dataset overview and phenotype summaries
        - Search and filter of sample records
        - Display of supplied file-level and sample-level QC results
        - CSV export of filtered phenotype records

        **Not implemented yet**
        - Re-running the original genotype QC pipeline
        - AI-based data-quality explanations
        - Variant-to-phenotype recalculation
        - CPIC guideline matching or medication recommendations
        - Clinical decision support

        The values shown are read from the supplied files. This prototype does
        not independently validate or clinically interpret genotype data.
        """
    )
    st.warning(
        "Research-use prototype only. It is not a diagnostic tool and must not "
        "be used to make treatment decisions."
    )
