import streamlit as st
import yaml
import os

# Load Configuration
def load_config():
    with open("config.yaml", "r") as f:
        return yaml.safe_load(f)

config = load_config()

st.set_page_config(page_title="Germline Pipeline", layout="wide")

st.title("🧬 Germline Variant Calling Pipeline")
st.markdown("Based on GATK Best Practices")

# Sidebar for Navigation
page = st.sidebar.radio("Navigation", ["Configuration", "Run Pipeline", "Results"])

if page == "Configuration":
    st.header("⚙️ Configuration")
    st.subheader("Tools Paths")
    st.json(config['tools'])
    
    st.subheader("Resources")
    st.json(config['resources'])

elif page == "Run Pipeline":
    st.header("🚀 Run Pipeline")
    
    # Input Selection
    st.subheader("Input Data")
    st.info("For large FASTQ files, please provide the absolute path to the files on your system.")
    
    col1, col2 = st.columns(2)
    with col1:
        fastq_r1 = st.text_input("Path to FASTQ R1", "path/to/sample_R1.fastq.gz")
    with col2:
        fastq_r2 = st.text_input("Path to FASTQ R2", "path/to/sample_R2.fastq.gz")
    
    sample_name = st.text_input("Sample Name", "Sample_001")
    
    if st.button("Start Pipeline"):
        if fastq_r1 and fastq_r2 and sample_name:
            st.success(f"Starting pipeline for {sample_name}...")
            
            # Progress tracking
            progress_bar = st.progress(0)
            status_text = st.empty()
            log_area = st.empty()
            logs = []
            
            def update_progress(step, msg):
                logs.append(f"[{step}] {msg}")
                status_text.text(f"{step}: {msg}")
                log_area.code("\n".join(logs[-10:])) # Show last 10 logs
                
                # Simple progress mapping
                steps = ["QC", "Alignment", "Processing", "Variant Calling", "Filtering", "Annotation", "Complete"]
                if step in steps:
                    idx = steps.index(step)
                    progress_bar.progress((idx + 1) / len(steps))
            
            try:
                from pipeline.manager import PipelineManager
                manager = PipelineManager(config)
                success, result = manager.run(fastq_r1, fastq_r2, sample_name, progress_callback=update_progress)
                
                if success:
                    st.balloons()
                    st.success(f"Pipeline completed successfully! Output: {result}")
                else:
                    st.error(f"Pipeline failed: {result}")
            except Exception as e:
                st.error(f"An error occurred: {e}")
                
        else:
            st.error("Please provide paths for both R1 and R2 FASTQ files and a sample name.")

elif page == "Results":
    st.header("📊 Results")
    
    results_dir = config.get('output_dir', './results')
    if os.path.exists(results_dir):
        st.write(f"Results directory: `{results_dir}`")
        
        # List VCFs
        vcfs = [f for f in os.listdir(os.path.join(results_dir, "annotate")) if f.endswith(".vcf")] if os.path.exists(os.path.join(results_dir, "annotate")) else []
        
        if vcfs:
            selected_vcf = st.selectbox("Select VCF to view", vcfs)
            st.write(f"Selected: {selected_vcf}")
            # Could add VCF parsing/visualization here
        else:
            st.info("No annotated VCFs found yet.")
            
        # List QC Reports
        qc_dir = os.path.join(results_dir, "qc")
        if os.path.exists(qc_dir):
            st.subheader("QC Reports")
            qc_files = [f for f in os.listdir(qc_dir) if f.endswith(".html")]
            for f in qc_files:
                st.write(f"- {f} (Open manually in browser)")
    else:
        st.info("No results directory found.")
