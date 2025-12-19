import os
from .utils import run_command

def run_alignment(r1, r2, sample_name, output_dir, config):
    """
    Aligns reads to reference using BWA-MEM2 and converts to BAM.
    """
    bwa_bin = config['tools']['bwa']
    samtools_bin = config['tools']['samtools']
    ref_fasta = config['resources']['reference_fasta']
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    output_bam = os.path.join(output_dir, f"{sample_name}.bam")
    
    # Read Group string
    rg = f"@RG\\tID:{sample_name}\\tSM:{sample_name}\\tPL:ILLUMINA"
    
    # Pipe bwa output to samtools view to create BAM directly
    cmd = f"{bwa_bin} mem -R \"{rg}\" {ref_fasta} {r1} {r2} | {samtools_bin} view -bS - > {output_bam}"
    
    return run_command(cmd), output_bam
