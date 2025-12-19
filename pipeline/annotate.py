import os
from .utils import run_command

def run_vep(input_vcf, output_dir, config):
    vep_bin = config['tools']['vep']
    vep_cache = config['resources']['vep_cache']
    ref_fasta = config['resources']['reference_fasta']
    
    base_name = os.path.basename(input_vcf).replace(".filtered.vcf.gz", "")
    output_vcf = os.path.join(output_dir, f"{base_name}.annotated.vcf")
    
    # Basic VEP command
    cmd = f"{vep_bin} -i {input_vcf} -o {output_vcf} --cache --dir_cache {vep_cache} --fasta {ref_fasta} --vcf --force_overwrite"
    success, msg = run_command(cmd)
    return success, msg, output_vcf
