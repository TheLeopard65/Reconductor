#!/usr/bin/env python3
import os
import sys
import argparse
import pyfiglet
from pathlib import Path
from pyfiglet import Figlet
from datetime import datetime
from colorama import Fore, Style

sys.path.append(str(Path(__file__).parent / "modules"))
from modules.base import RED, GREEN, YELLOW, RESET
from modules.crtsh import CRTshModule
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
    try:
        ascii_title = pyfiglet.figlet_format("Reconductor", font="slant")
    except Exception:
        ascii_title = pyfiglet.figlet_format("Reconductor")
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
            with open(args.domain_list) as f:
                self.domains = [line.strip() for line in f if line.strip()]
        else:
            print(f"{RED}[-] Provide -d or -l{RESET}")
            sys.exit(1)

        if args.wordlist: self.wordlist = args.wordlist
        else:
            # Check environment variable (for Docker)
            env_wordlist = os.environ.get("DEFAULT_WORDLIST")
            if env_wordlist and Path(env_wordlist).exists(): self.wordlist = env_wordlist
            else: self.wordlist = "/usr/share/seclists/Discovery/DNS/subdomains-top1million-20000.txt"

        if not Path(self.wordlist).exists():
            print(f"{RED}[-] Wordlist not found: {self.wordlist}{RESET}")
            print(f"{YELLOW}[!] Provide a valid wordlist with -w or set DEFAULT_WORDLIST env variable{RESET}")
            sys.exit(1)

        if not Path(self.wordlist).exists():
            print(f"{RED}[-] Wordlist not found: {self.wordlist}{RESET}")
            print(f"{YELLOW}[!] Install seclists with: sudo apt install seclists (or provide custom wordlist){RESET}")
            sys.exit(1)

        self.output_dir = create_output_dir()
        print(f"{YELLOW}[+] Output directory: {self.output_dir}{RESET}")

        self.modules = {
            'crtsh': CRTshModule(args, self.base_dir, self.domains, self.wordlist, self.output_dir),
            'bruteforce': BruteforceModule(args, self.base_dir, self.domains, self.wordlist, self.output_dir),
            'merge': MergeModule(args, self.base_dir, self.domains, self.wordlist, self.output_dir),
            'resolve': ResolveModule(args, self.base_dir, self.domains, self.wordlist, self.output_dir),
            'wappalyze': WappalyzerModule(args, self.base_dir, self.domains, self.wordlist, self.output_dir),
        }

    def run_crtsh(self): self.modules['crtsh'].run()
    def run_bruteforce(self): self.modules['bruteforce'].run()
    def run_merge(self): self.modules['merge'].run()
    def run_resolve(self): self.modules['resolve'].run()
    def run_wappalyzer(self): self.modules['wappalyze'].run()

    def run_all(self):
        self.run_crtsh()
        self.run_bruteforce()
        self.run_merge()
        if self.args.resolve: self.run_resolve()
        if self.args.wappalyzer: self.run_wappalyzer()

def main():
    banner()
    parser = argparse.ArgumentParser(
        description=argparse.SUPPRESS, usage=argparse.SUPPRESS,
        formatter_class=lambda prog: argparse.HelpFormatter(prog, max_help_position=40)
    )
    parser.add_argument("-d", "--domain", help="Specify a Single domain as target")
    parser.add_argument("-l", "--domlist", help="Sepcify a File with list of domains")
    parser.add_argument("-w", "--wordlist", help="Specify a Custom wordlist path to use")
    parser.add_argument("-f", "--userfile", help="specify User subdomains file to merge into")
    parser.add_argument("-r", "--resolve", action="store_true", help="Specify to resolve subdomains to IP Addresses")
    parser.add_argument("--wappalyzer", action="store_true", help="Specify to run backend technology detection scan")
    parser.add_argument("--crtsh", action="store_true", help="Specify to run only the crt.sh Module")
    parser.add_argument("--bruteforce", action="store_true", help="Specify to run only the DNS brute‑force Module")
    parser.add_argument("--merge", action="store_true", help="Specify to run only the Output merging Action")
    parser.add_argument("--resolve-only", action="store_true", help="Specify to run the IP resolution Action")
    parser.add_argument("-a", "--all", action="store_true", help="Specify to run all four (4) modules simultanously")
    args = parser.parse_args()

    if not (args.domain or args.domlist): parser.error("Need -d or -l")
    recon = Reconductor(args)
    config_path = log_config(
        recon.output_dir,
        recon.domains,
        recon.wordlist,
        args
    )
    print(f"{GREEN}[✓] Scan configuration setting saved to {config_path}{RESET}")

    if args.all: recon.run_all()
    else:
        ran = False
        if args.crtsh: recon.run_crtsh(); ran = True
        if args.bruteforce: recon.run_bruteforce(); ran = True
        if args.merge: recon.run_merge(); ran = True
        if args.resolve_only: recon.run_resolve(); ran = True
        if args.wappalyzer: recon.run_wappalyzer(); ran = True
        if not ran:
            print(f"{YELLOW}[!] No module selected. Use -a or specify --crtsh, --bruteforce, etc.{RESET}")

if __name__ == "__main__": main()
