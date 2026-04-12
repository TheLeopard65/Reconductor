from .base import BaseModule
import subprocess
import shutil

class SubfinderModule(BaseModule):
    def run(self):
        if not shutil.which("subfinder"):
            self.print_error("Subfinder not found in PATH. Please install it.")
            return
        self.print_status("Running Subfinder passive enumeration")
        output_file = self.get_output_path("subfinder.txt", module='subfinder')
        for domain in self.domains:
            cmd = ["subfinder", "-d", domain, "-silent", "-o", str(output_file)]
            try:
                subprocess.run(cmd, check=True, timeout=300)
                self.print_status(f"Subfinder completed for {domain}")
            except subprocess.TimeoutExpired:
                self.print_error(f"Subfinder timed out for {domain}")
            except subprocess.CalledProcessError as e:
                self.print_error(f"Subfinder failed for {domain}: {e}")
        output_file.touch()
        self.print_status(f"Subfinder output saved to {output_file}")
