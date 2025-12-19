import os
from .utils import run_command

def run_fastqc(input_file, output_dir, config):
    """
    Runs FastQC on the input file.
    """
    fastqc_bin = config['tools']['fastqc']
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    cmd = f"{fastqc_bin} -o {output_dir} {input_file}"
    return run_command(cmd)
