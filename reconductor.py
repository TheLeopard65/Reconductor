#!/usr/bin/env python3
import os
import sys
import argparse
import pyfiglet
from pathlib import Path
from datetime import datetime
from colorama import Fore, Style

sys.path.append(str(Path(__file__).parent / "modules"))
from modules.base import RED, GREEN, YELLOW, RESET
from modules.crtsh import CRTshModule
from modules.amass import AmassModule
from modules.subfinder import SubfinderModule
from modules.assetfinder import AssetfinderModule
from modules.bruteforce import BruteforceModule
from modules.merge import MergeModule
from modules.resolve import ResolveModule
from modules.wappalyze import WappalyzerModule
from modules.logger import log_config
from modules.utils import create_output_dir

def banner():
    TITLE = Fore.LIGHTCYAN_EX
    RESET = Style.RESET_ALL
    BOLD = Style.BRIGHT
    DIM = Style.DIM
    print(BOLD + TITLE + "#" * 80 + RESET)
    try: ascii_title = pyfiglet.figlet_format("Reconductor", font="slant")
    except Exception: ascii_title = pyfiglet.figlet_format("Reconductor")
    print(BOLD + TITLE + ascii_title + RESET)
    print(DIM + "[#>] An automated Python3 based DNS reconnaissance Framework - By TheLeopard65." + RESET)
    print(BOLD + TITLE + "#" * 80 + RESET)

class Reconductor:
    def __init__(self, args):
        self.args = args
        self.base_dir = Path(__file__).resolve().parent
        self.domains = []
        if args.domain: self.domains = [args.domain]
        elif args.domlist:
            with open(args.domlist) as f:
                self.domains = [line.strip() for line in f if line.strip()]
        else:
            print(f"{RED}[-] Provide -d or -l{RESET}")
            sys.exit(1)

        # Wordlist handling
        if args.wordlist: self.wordlist = args.wordlist
        else:
            env_wordlist = os.environ.get("DEFAULT_WORDLIST")
            if env_wordlist and Path(env_wordlist).exists(): self.wordlist = env_wordlist
            else: self.wordlist = "/usr/share/seclists/Discovery/DNS/subdomains-top1million-20000.txt"

        if not Path(self.wordlist).exists():
            print(f"{RED}[-] Wordlist not found: {self.wordlist}{RESET}")
            print(f"{YELLOW}[!] Provide a valid wordlist with -w or set DEFAULT_WORDLIST env variable{RESET}")
            sys.exit(1)

        self.output_dir = create_output_dir()
        print(f"{YELLOW}[+] Output directory: {self.output_dir}{RESET}")

        # Instantiate modules
        self.modules = {
            'crtsh': CRTshModule(args, self.base_dir, self.domains, self.wordlist, self.output_dir),
            'amass': AmassModule(args, self.base_dir, self.domains, self.wordlist, self.output_dir),
            'subfinder': SubfinderModule(args, self.base_dir, self.domains, self.wordlist, self.output_dir),
            'assetfinder': AssetfinderModule(args, self.base_dir, self.domains, self.wordlist, self.output_dir),
            'bruteforce': BruteforceModule(args, self.base_dir, self.domains, self.wordlist, self.output_dir),
            'merge': MergeModule(args, self.base_dir, self.domains, self.wordlist, self.output_dir),
            'resolve': ResolveModule(args, self.base_dir, self.domains, self.wordlist, self.output_dir),
            'wappalyze': WappalyzerModule(args, self.base_dir, self.domains, self.wordlist, self.output_dir),
        }
        self._merged_done = False

    # Individual module runners
    def run_crtsh(self): self.modules['crtsh'].run()
    def run_amass(self): self.modules['amass'].run()
    def run_subfinder(self): self.modules['subfinder'].run()
    def run_assetfinder(self): self.modules['assetfinder'].run()
    def run_bruteforce(self): self.modules['bruteforce'].run()
    def run_merge(self):
        self.modules['merge'].run()
        self._merged_done = True

    def run_resolve(self):
        self.ensure_merged()
        self.modules['resolve'].run()

    def run_wappalyzer(self):
        self.ensure_merged()
        self.modules['wappalyze'].run()

    def ensure_merged(self):
        """Run merge if subdomains.txt is missing or merge hasn't been run yet."""
        subdomains_file = self.output_dir / "subdomains.txt"
        if not subdomains_file.exists() or not self._merged_done:
            self.run_merge()

    def run_passive(self):
        """Run all enabled passive modules (crt.sh, amass, subfinder, assetfinder)."""
        self.run_crtsh()
        if self.args.amass: self.run_amass()
        if self.args.subfinder: self.run_subfinder()
        if self.args.assetfinder: self.run_assetfinder()

    def run_all(self):
        self.run_passive()
        self.run_bruteforce()
        self.run_merge()
        if self.args.resolve: self.run_resolve()
        if self.args.wappalyzer: self.run_wappalyzer()

def main():
    banner()
    parser = argparse.ArgumentParser(
        description="Reconductor - Automated Reconnaissance Framework",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        usage="%(prog)s -d domain [options]"
    )
    parser.add_argument("-d", "--domain", help="Single target domain")
    parser.add_argument("-l", "--domlist", help="File containing list of domains")
    parser.add_argument("-w", "--wordlist", help="Custom wordlist for DNS brute-force")
    parser.add_argument("-f", "--userfile", help="Additional subdomains file to merge")
    parser.add_argument("-r", "--resolve", action="store_true", help="Perform IP resolution (dnsx or fallback)")
    parser.add_argument("--wappalyzer", action="store_true", help="Run technology stack detection")

    # Passive enumeration tool selection
    parser.add_argument("--amass", action="store_true", help="Enable Amass passive enumeration")
    parser.add_argument("--subfinder", action="store_true", help="Enable Subfinder passive enumeration")
    parser.add_argument("--assetfinder", action="store_true", help="Enable Assetfinder passive enumeration")

    # Module‑specific flags for standalone runs
    parser.add_argument("--crtsh", action="store_true", help="Run only crt.sh module")
    parser.add_argument("--bruteforce", action="store_true", help="Run only DNS brute‑force module")
    parser.add_argument("--merge", action="store_true", help="Run only merging/filtering")
    parser.add_argument("--resolve-only", action="store_true", help="Run only IP resolution")
    parser.add_argument("-a", "--all", action="store_true", help="Run full workflow (passive+active+merge+optional)")

    args = parser.parse_args()
    if not (args.domain or args.domlist): parser.error("Either -d or -l is required")
    recon = Reconductor(args)

    # Save configuration
    config_path = log_config(recon.output_dir, recon.domains, recon.wordlist, args)
    print(f"{GREEN}[✓] Scan configuration saved to {config_path}{RESET}")

    if args.all: recon.run_all()
    else:
        ran = False
        # Standalone flags
        if args.crtsh: recon.run_crtsh(); ran = True
        if args.amass: recon.run_amass(); ran = True
        if args.subfinder: recon.run_subfinder(); ran = True
        if args.assetfinder: recon.run_assetfinder(); ran = True
        if args.bruteforce: recon.run_bruteforce(); ran = True
        if args.merge: recon.run_merge(); ran = True
        if args.resolve_only: recon.run_resolve(); ran = True
        if args.wappalyzer: recon.run_wappalyzer(); ran = True

        # If passive flags were given without --all, run only those passive tools
        if (args.amass or args.subfinder or args.assetfinder) and not ran:
            recon.run_passive()
            ran = True

        if not ran:
            print(f"{YELLOW}[!] No module selected. Use -a or specify individual modules.{RESET}")

if __name__ == "__main__": main()
