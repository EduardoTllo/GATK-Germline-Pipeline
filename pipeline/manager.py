import os
import logging
from . import qc, align, process, call, annotate

class PipelineManager:
    def __init__(self, config):
        self.config = config
        self.output_dir = config['output_dir']
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            
    def run(self, r1, r2, sample_name, progress_callback=None):
        """
        Runs the full pipeline.
        progress_callback: function(step_name, status_message)
        """
        def log(step, msg):
            logging.info(f"[{step}] {msg}")
            if progress_callback:
                progress_callback(step, msg)
                
        # Step 1: QC
        log("QC", "Running FastQC...")
        qc_dir = os.path.join(self.output_dir, "qc")
        success, msg = qc.run_fastqc(r1, qc_dir, self.config)
        if not success: return False, f"QC failed: {msg}"
        qc.run_fastqc(r2, qc_dir, self.config) # Run for R2 as well
        
        # Step 2: Alignment
        log("Alignment", "Running BWA-MEM2...")
        align_dir = os.path.join(self.output_dir, "align")
        success, msg, bam_file = align.run_alignment(r1, r2, sample_name, align_dir, self.config)
        if not success: return False, f"Alignment failed: {msg}"
        
        # Step 3: Processing
        log("Processing", "Sorting BAM...")
        process_dir = os.path.join(self.output_dir, "process")
        success, msg, sorted_bam = process.sort_bam(bam_file, process_dir, self.config)
        if not success: return False, f"Sorting failed: {msg}"
        
        log("Processing", "Marking Duplicates...")
        success, msg, dedup_bam = process.mark_duplicates(sorted_bam, process_dir, self.config)
        if not success: return False, f"MarkDuplicates failed: {msg}"
        
        log("Processing", "BQSR...")
        success, msg, bqsr_bam = process.bqsr(dedup_bam, process_dir, self.config)
        if not success: return False, f"BQSR failed: {msg}"
        
        # Step 4: Variant Calling
        log("Variant Calling", "HaplotypeCaller...")
        call_dir = os.path.join(self.output_dir, "call")
        success, msg, gvcf = call.run_haplotype_caller(bqsr_bam, call_dir, self.config)
        if not success: return False, f"HaplotypeCaller failed: {msg}"
        
        log("Variant Calling", "GenotypeGVCFs...")
        success, msg, vcf = call.run_genotype_gvcfs(gvcf, call_dir, self.config)
        if not success: return False, f"GenotypeGVCFs failed: {msg}"
        
        # Step 5: Filtering
        log("Filtering", "VariantFiltration...")
        success, msg, filtered_vcf = call.run_variant_filtration(vcf, call_dir, self.config)
        if not success: return False, f"VariantFiltration failed: {msg}"
        
        # Step 6: Annotation
        log("Annotation", "VEP...")
        annotate_dir = os.path.join(self.output_dir, "annotate")
        success, msg, final_vcf = annotate.run_vep(filtered_vcf, annotate_dir, self.config)
        if not success: return False, f"VEP failed: {msg}"
        
        log("Complete", f"Pipeline finished successfully. Output: {final_vcf}")
        return True, final_vcf
