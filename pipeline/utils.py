import subprocess
import logging

def run_command(command):
    """
    Executes a shell command and logs the output.
    Returns True if successful, False otherwise.
    """
    logging.info(f"Running command: {command}")
    try:
        process = subprocess.Popen(
            command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
        )
        stdout, stderr = process.communicate()
        
        if stdout:
            logging.info(stdout)
        if stderr:
            logging.warning(stderr)
            
        if process.returncode != 0:
            logging.error(f"Command failed with return code {process.returncode}")
            return False, stderr
            
        return True, stdout
    except Exception as e:
        logging.error(f"Execution failed: {e}")
        return False, str(e)
