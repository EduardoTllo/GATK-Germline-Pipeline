# Germline Variant Calling Pipeline

A bioinformatics pipeline for Germline Variant Calling (Hereditary/PGx) based on GATK Best Practices, wrapped in a Streamlit GUI.

## Features
- **QC**: FastQC
- **Alignment**: BWA-MEM2
- **Processing**: GATK SortSam, MarkDuplicates, BQSR
- **Variant Calling**: GATK HaplotypeCaller (GVCF mode)
- **Annotation**: Ensembl VEP

## Prerequisites
Ensure the following tools are installed and accessible in your system path or configured in `config.yaml`:
- `fastqc`
- `bwa-mem2`
- `samtools`
- `gatk`
- `vep`

Python dependencies:
```bash
pip install -r requirements.txt
```

## Usage
1.  **Configure**: Edit `config.yaml` to point to your reference genome and tool paths.
2.  **Run**: Start the Streamlit app:
    ```bash
    streamlit run app.py
    ```
3.  **Interface**:
    - Go to the **Run Pipeline** tab.
    - Enter the paths to your FASTQ files (R1 and R2).
    - Click **Start Pipeline**.

## Output
Results will be saved in the `results/` directory (or as configured in `config.yaml`).
