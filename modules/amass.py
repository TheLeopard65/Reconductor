from .base import BaseModule
import subprocess
import shutil

class AmassModule(BaseModule):
    def run(self):
        if not shutil.which("amass"):
            self.print_error("Amass not found in PATH. Please install it.")
            return
        self.print_status("Running Amass passive enumeration")
        output_file = self.get_output_path("amass.txt", module='amass')
        for domain in self.domains:
            cmd = ["amass", "enum", "-passive", "-d", domain, "-o", str(output_file)]
            try:
                # Redirect stderr to suppress "Checking for new libpostal..." noise
                subprocess.run(cmd, check=True, timeout=600, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                self.print_status(f"Amass completed for {domain}")
            except subprocess.TimeoutExpired:
                self.print_error(f"Amass timed out for {domain}")
            except subprocess.CalledProcessError as e:
                self.print_error(f"Amass failed for {domain}: {e}")
        output_file.touch()
        self.print_status(f"Amass output saved to {output_file}")
