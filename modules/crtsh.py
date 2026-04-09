from .base import BaseModule
import requests
import json
import time

class CRTshModule(BaseModule):
    def run(self):
        self.print_status("Running crt.sh enumeration")
        output_file = self.get_output_path("crtsh.txt", module='crtsh')
        all_subs = set()
        for target in self.domains:
            self.print_status(f"Querying crt.sh for {target}")
            try:
                url = f"https://crt.sh/?q=%25.{target}&output=json"
                resp = requests.get(url, timeout=30)
                if resp.status_code == 200:
                    data = resp.json()
                    for entry in data:
                        name = entry.get('name_value', '')
                        for sub in name.split('\n'):
                            sub = sub.strip().lower()
                            if sub.endswith(f".{target}") or sub == target: all_subs.add(sub)
                time.sleep(1)  # polite rate limiting
            except Exception as e: self.print_error(f"crt.sh error for {target}: {e}")
        with open(output_file, 'w') as f:
            for sub in sorted(all_subs): f.write(f"{sub}\n")
        self.print_status(f"crt.sh found {len(all_subs)} subdomains +---> {output_file}")
