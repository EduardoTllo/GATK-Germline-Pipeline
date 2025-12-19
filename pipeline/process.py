import os
from .utils import run_command

def sort_bam(input_bam, output_dir, config):
    gatk_bin = config['tools']['gatk']
    base_name = os.path.basename(input_bam).replace(".bam", "")
    output_bam = os.path.join(output_dir, f"{base_name}.sorted.bam")
    
    cmd = f"{gatk_bin} SortSam -I {input_bam} -O {output_bam} -SO coordinate"
    success, msg = run_command(cmd)
    return success, msg, output_bam

def mark_duplicates(input_bam, output_dir, config):
    gatk_bin = config['tools']['gatk']
    base_name = os.path.basename(input_bam).replace(".sorted.bam", "")
    output_bam = os.path.join(output_dir, f"{base_name}.dedup.bam")
    metrics_file = os.path.join(output_dir, f"{base_name}.dedup.metrics")
    
    cmd = f"{gatk_bin} MarkDuplicates -I {input_bam} -O {output_bam} -M {metrics_file}"
    success, msg = run_command(cmd)
    return success, msg, output_bam

def bqsr(input_bam, output_dir, config):
    gatk_bin = config['tools']['gatk']
    ref_fasta = config['resources']['reference_fasta']
    dbsnp = config['resources']['dbsnp']
    known_indels = config['resources']['known_indels']
    
    base_name = os.path.basename(input_bam).replace(".dedup.bam", "")
    recal_table = os.path.join(output_dir, f"{base_name}.recal_data.table")
    output_bam = os.path.join(output_dir, f"{base_name}.bqsr.bam")
    
    # BaseRecalibrator
    cmd_recal = f"{gatk_bin} BaseRecalibrator -I {input_bam} -R {ref_fasta} --known-sites {dbsnp} --known-sites {known_indels} -O {recal_table}"
    success_recal, msg_recal = run_command(cmd_recal)
    if not success_recal:
        return False, msg_recal, None
        
    # ApplyBQSR
    cmd_apply = f"{gatk_bin} ApplyBQSR -I {input_bam} -R {ref_fasta} --bqsr-recal-file {recal_table} -O {output_bam}"
    success_apply, msg_apply = run_command(cmd_apply)
    
    return success_apply, msg_apply, output_bam
