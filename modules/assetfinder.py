from .base import BaseModule
import subprocess
import shutil

class AssetfinderModule(BaseModule):
    def run(self):
        if not shutil.which("assetfinder"):
            self.print_error("Assetfinder not found in PATH. Please install it.")
            return
        self.print_status("Running Assetfinder passive enumeration")
        output_file = self.get_output_path("assetfinder.txt", module='assetfinder')
        with open(output_file, 'w') as f:
            for domain in self.domains:
                try:
                    result = subprocess.run(["assetfinder", "--subs-only", domain], capture_output=True, text=True, timeout=120, check=True)
                    f.write(result.stdout)
                    self.print_status(f"Assetfinder completed for {domain}")
                except subprocess.TimeoutExpired:
                    self.print_error(f"Assetfinder timed out for {domain}")
                except subprocess.CalledProcessError as e:
                    self.print_error(f"Assetfinder failed for {domain}: {e}")
        self.print_status(f"Assetfinder output saved to {output_file}")
