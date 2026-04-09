from .base import BaseModule
from pathlib import Path

class MergeModule(BaseModule):
    def run(self):
        self.print_warning("Merging and filtering subdomains")
        source_files = [
            self.get_output_path("crtsh.txt", module='crtsh'),
            self.get_output_path("bruteforce.txt", module='bruteforce'),
        ]
        if self.args.user_file and Path(self.args.user_file).exists():
            source_files.append(Path(self.args.user_file))

        all_subs = set()
        for fpath in source_files:
            if fpath.exists():
                with open(fpath, 'r') as f:
                    for line in f:
                        line = line.strip().lower()
                        if line and not line.startswith('#'): all_subs.add(line)

        # Save all raw subdomains
        all_file = self.get_output_path("all_subdomains.txt")
        with open(all_file, 'w') as f:
            for sub in sorted(all_subs):
                f.write(f"{sub}\n")

        # Filter only those ending with target domains
        valid = set()
        for sub in all_subs:
            for domain in self.domains:
                if sub == domain or sub.endswith(f".{domain}"):
                    valid.add(sub)
                    break

        final_file = self.get_output_path("subdomains.txt")
        with open(final_file, 'w') as f:
            for sub in sorted(valid): f.write(f"{sub}\n")
        self.print_status(f"Merged {len(valid)} unique subdomains +---> {final_file}")
