import os
from .utils import run_command

def run_haplotype_caller(input_bam, output_dir, config):
    gatk_bin = config['tools']['gatk']
    ref_fasta = config['resources']['reference_fasta']
    
    base_name = os.path.basename(input_bam).replace(".bqsr.bam", "")
    output_vcf = os.path.join(output_dir, f"{base_name}.g.vcf.gz")
    
    # Using -ERC GVCF for germline calling best practices
    cmd = f"{gatk_bin} HaplotypeCaller -R {ref_fasta} -I {input_bam} -O {output_vcf} -ERC GVCF"
    success, msg = run_command(cmd)
    return success, msg, output_vcf

def run_genotype_gvcfs(input_gvcf, output_dir, config):
    # For single sample, we still need to genotype the GVCF to get a VCF
    gatk_bin = config['tools']['gatk']
    ref_fasta = config['resources']['reference_fasta']
    
    base_name = os.path.basename(input_gvcf).replace(".g.vcf.gz", "")
    output_vcf = os.path.join(output_dir, f"{base_name}.vcf.gz")
    
    cmd = f"{gatk_bin} GenotypeGVCFs -R {ref_fasta} -V {input_gvcf} -O {output_vcf}"
    success, msg = run_command(cmd)
    return success, msg, output_vcf

def run_variant_filtration(input_vcf, output_dir, config):
    gatk_bin = config['tools']['gatk']
    ref_fasta = config['resources']['reference_fasta']
    
    base_name = os.path.basename(input_vcf).replace(".vcf.gz", "")
    output_vcf = os.path.join(output_dir, f"{base_name}.filtered.vcf.gz")
    
    # Basic hard filtering for SNPs (example values)
    filter_exp = "\"QD < 2.0 || FS > 60.0 || MQ < 40.0 || MQRankSum < -12.5 || ReadPosRankSum < -8.0\""
    
    cmd = f"{gatk_bin} VariantFiltration -R {ref_fasta} -V {input_vcf} -O {output_vcf} --filter-expression {filter_exp} --filter-name \"basic_snp_filter\""
    success, msg = run_command(cmd)
    return success, msg, output_vcf
