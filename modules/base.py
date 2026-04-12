#!/usr/bin/env python3
import warnings
from urllib3.exceptions import InsecureRequestWarning
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", category=InsecureRequestWarning)

import sys
from pathlib import Path
from datetime import datetime

RED = '\033[31m'
GREEN = '\033[32m'
YELLOW = '\033[33m'
BLUE = '\033[34m'
CYAN = '\033[36m'
RESET = '\033[0m'

class BaseModule:
    def __init__(self, args, base_dir, domains, wordlist, output_dir):
        self.args = args
        self.base_dir = Path(base_dir)
        self.domains = domains
        self.wordlist = wordlist
        self.output_dir = Path(output_dir)

        # Create subdirectories for each module
        self.subdirs = {
            'crtsh': self.output_dir / 'crtsh',
            'amass': self.output_dir / 'amass',
            'subfinder': self.output_dir / 'subfinder',
            'assetfinder': self.output_dir / 'assetfinder',
            'bruteforce': self.output_dir / 'bruteforce',
            'resolve': self.output_dir / 'resolve',
            'wappalyzer': self.output_dir / 'wappalyzer',
        }

        for d in self.subdirs.values(): d.mkdir(parents=True, exist_ok=True)

    def get_output_path(self, filename, module=None):
        """Return path inside module subdir if module given, else in root output_dir."""
        if module and module in self.subdirs: return self.subdirs[module] / filename
        return self.output_dir / filename

    def print_error(self, message): print(f"{RED}[-] {message}{RESET}")
    def print_warning(self, message): print(f"{YELLOW}[!] {message}{RESET}")

    def print_status(self, message, color='GREEN'):
        color_code = {'GREEN': GREEN, 'YELLOW': YELLOW, 'CYAN': CYAN}.get(color, RESET)
        print(f"{color_code}[+] {message}{RESET}")
