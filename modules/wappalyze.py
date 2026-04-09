from Wappalyzer import Wappalyzer, WebPage
from .base import BaseModule
import concurrent.futures
import json

class WappalyzerModule(BaseModule):
    def run(self):
        self.print_status("Detecting technologies with Wappalyzer")
        subs_file = self.get_output_path("subdomains.txt")
        if not subs_file.exists():
            self.print_error("subdomains.txt not found. Run merge first.")
            return
        with open(subs_file, 'r') as f:
            targets = [line.strip() for line in f if line.strip()]

        wappalyzer = Wappalyzer.latest()
        results = {}

        def check_target(target):
            for scheme in ('https', 'http'):
                url = f"{scheme}://{target}"
                try:
                    webpage = WebPage.new_from_url(url, timeout=10, verify=False)
                    techs = wappalyzer.analyze(webpage)
                    if techs: return target, sorted(techs)
                except Exception: continue
            return target, []

        with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
            future_to_target = {executor.submit(check_target, t): t for t in targets}
            for future in concurrent.futures.as_completed(future_to_target):
                t, techs = future.result()
                if techs:
                    results[t] = techs
                    self.print_status(f"{t}: {', '.join(techs)}", color='CYAN')

        out_file = self.get_output_path("wappalyzer.json", module='wappalyzer')
        with open(out_file, 'w') as f: json.dump(results, f, indent=2)
        self.print_status(f"Wappalyzer results +---> {out_file}")
