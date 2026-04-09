# UNIDIG - Automated Reconnaissance Tool

UNIDIG is a modular, automated reconnaissance tool designed for penetration testers and bug bounty hunters. It combines multiple subdomain enumeration and technology detection tools into a single, organized workflow with timestamped output directories for each scan.

## Features

- **Multi-tool Integration**: Combines Amass, Subfinder, Assetfinder, crt.sh, and dnscan
- **Technology Detection**: Integrates Wappalyzer for technology stack identification
- **Modular Design**: Each tool is implemented as a separate, reusable module
- **Organized Output**: Automatic timestamped directories for each scan
- **Flexible Execution**: Run individual tools or complete workflows
- **Subdomain Merging**: Deduplicates and filters subdomains from multiple sources
- **IP Resolution**: Resolves discovered subdomains to IP addresses using dnsx

## Installation

### Prerequisites

- **Operating System**: Linux (Kali Linux recommended)
- **Python**: Version 3.8 or Above
- **Git**: For cloning repositories

### System Dependencies

Install required system tools:

```bash
# Install core tools via apt
sudo apt update
sudo apt install -y subfinder assetfinder dnsx amass git curl jq python3 python3-pip -y

# Or use the included apt-packages.txt
cat apt-packages.txt | xargs sudo apt install -y
```

### Python Dependencies

Create a virtual environment and install Python packages:

```bash
# Create virtual environment
python3 -m venv tool-venv
source tool-venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Alternative: Install manually
pip install python-Wappalyzer beautifulsoup4 setuptools requests lxml
```

---

### Project Setup

1. Clone or Download the ZIP file for the UNIDIG project on to your system.
2. Tool will automatically download dnscan on first use (if git is available)

## Docker Setup

UNIDIG can be run in a Docker container with all dependencies pre-installed.

### Prerequisites

- Docker: [Install Docker](https://docs.docker.com/get-docker/)
- Docker Compose (optional): [Install Docker Compose](https://docs.docker.com/compose/install/)

### Quick Start with Docker

**Option 1: Using Makefile (Recommended)**

```bash
# Build the Docker image
make build

# Run a scan
docker run --rm -v $(pwd)/output:/app/output unidig:latest -d example.com -a

# Or use the test command
make test

---

## Usage

### Basic Examples

**Run all modules against a single domain:**
```bash
python3 unidig-main.py -d example.com -a
```

**Run specific modules:**
```bash
python3 unidig-main.py -d example.com --subfinder --assetfinder --crtsh --wappalyzer --merge --dnscan --resolve-only
```

**Scan multiple domains from a file:**
```bash
python3 unidig-main.py -l domains.txt -a
```

**Use custom wordlist:**
```bash
python3 unidig-main.py -d example.com -w /path/to/wordlist.txt -a
```

**Merge custom subdomains file:**
```bash
python3 unidig-main.py -d example.com -f custom_subs.txt --merge
```

### Command Line Options

```
usage: unidig-main.py [-h] [-d DOMAIN] [-l DOMAIN_LIST] [-f USER_FILE] [-w WORDLIST] [-o OUTPUT] [-r] [--amass] [--subfinder] [--assetfinder] [--wappalyzer] [--crtsh] [--dnscan] [--merge] [--resolve-only] [-a]

UNIDIG - Automated Reconnaissance Tool

options:
  -h, --help            show this help message and exit
  -d, --domain DOMAIN   Single domain to scan
  -l, --domain-list DOMAIN_LIST
                        File containing list of domains
  -f, --user-file USER_FILE
                        File with subdomains to merge
  -w, --wordlist WORDLIST
                        Custom wordlist path
  -o, --output OUTPUT   Custom output directory (optional)
  -r, --resolve         Resolve subdomains to IPs
  --amass               Run only Amass
  --subfinder           Run only Subfinder
  --assetfinder         Run only Assetfinder
  --wappalyzer          Detect technologies using Wappalyzer
  --crtsh               Run only crt.sh
  --dnscan              Run only dnscan
  --merge               Run only merge & filter
  --resolve-only        Run only IP resolution
  -a, --all             Run all modules
```

## Modules

### Available Modules

| Module | Description | Output File |
|--------|-------------|-------------|
| **Amass** | OWASP Amass subdomain enumeration | `amass.txt` |
| **Subfinder** | Fast subdomain discovery | `subfinder.txt` |
| **Assetfinder** | Passive subdomain enumeration | `assetfinder.txt` |
| **crt.sh** | Certificate transparency logs | `crtsh.txt` |
| **dnscan** | DNS brute-force enumeration | `dnscan.txt`, `dnscan_subdomains.txt` |
| **Merge** | Deduplicate and filter subdomains | `subdomains.txt`, `all_subdomains.txt` |
| **Resolve** | DNS resolution to IP addresses | `IP-Addresses.txt` |
| **Wappalyzer** | Technology stack detection | `wappalyzer.json` |

### Module Execution Flow

When using `-a` (all modules), the execution follows this sequence:
1. Amass enumeration
2. Subfinder enumeration
3. Assetfinder enumeration
4. crt.sh certificate lookup
5. dnscan brute-force
6. Merge and filter subdomains
7. IP resolution (if `-r` flag is used)

## Output Structure

Each scan creates a timestamped directory with the following structure:

```
output/
└── scan_YYYYMMDD_HHMMSS/
    ├── scan_configuration.txt    # Scan parameters and configuration
    ├── amass.txt                 # Amass results
    ├── subfinder.txt             # Subfinder results
    ├── assetfinder.txt           # Assetfinder results
    ├── crtsh.txt                 # crt.sh results
    ├── dnscan.txt                # dnscan verbose output
    ├── dnscan_subdomains.txt     # dnscan extracted subdomains
    ├── dnscan_domains.txt        # dnscan input domains
    ├── all_subdomains.txt        # All subdomains before filtering
    ├── subdomains.txt            # Filtered and deduplicated subdomains
    ├── IP-Addresses.txt          # Resolved IP addresses
    └── wappalyzer.json           # Technology detection results (JSON)
```

### Example Output Files

**scan_configuration.txt:**
```txt
#=========== UNIDIG RUN CONFIGURATION ===========#
Scan Start Time   : 2026-01-24 16:51:28
Working Directory : /home/kali/Task-1
Output Directory  : /home/kali/Task-1/output/scan_20260124_165128

Targets:
  - safenatics.com

Wordlist File     : /usr/share/seclists/Discovery/DNS/subdomains-top1million-110000.txt
Subdomains File   : None

Modules Enabled for Scan:
  - Subfinder
  - Assetfinder
  - crt.sh
  - dnscan
  - Wappalyzer
  - Resolve IPs
...
```

## Project Structure

```
Task-1/
├── unidig-main.py           # Main orchestrator script
├── modules/                 # Tool-specific modules
│   ├── __init__.py
│   ├── base.py             # Base module with shared utilities
│   ├── amass.py
│   ├── subfinder.py
│   ├── assetfinder.py
│   ├── crtsh.py
│   ├── dnscan.py
│   ├── wappalyzer.py
│   ├── merge.py
│   └── resolve.py
├── dnscan/                  # Auto-downloaded dnscan tool
├── output/                  # Scan results directory
├── tool-venv/              # Python virtual environment
├── requirements.txt         # Python dependencies
├── apt-packages.txt        # System dependencies
└── README.md               # This file
```

## Tips & Best Practices

1. **Start with specific tools**: Use `--subfinder --assetfinder --crtsh` for quick initial recon
2. **Use custom wordlists**: Provide targeted wordlists with `-w` for better results
3. **Merge existing data**: Use `-f` to include your existing subdomain lists
4. **Check configurations**: Review `scan_configuration.txt` after each run
5. **Automate with scripts**: Create wrapper scripts for common recon workflows

## Troubleshooting

### Common Issues

**"Tool X is not installed!"**
- Install missing tools using apt: `sudo apt install toolname`
- Check `apt-packages.txt` for the complete list

**"Git is required to download dnscan"**
- Install git: `sudo apt install git`
- Or manually download dnscan to the `dnscan/` directory

**"Wordlist not found"**
- Default wordlist: `/usr/share/seclists/Discovery/DNS/subdomains-top1million-110000.txt`
- Install seclists: `sudo apt install seclists`
- Or specify custom wordlist with `-w`

**"Python-Wappalyzer not installed"**
- Install: `pip install python-Wappalyzer`
- Or: `pip install -r requirements.txt`

## Legal & Ethical Use

*IMPORTANT**: This tool is for authorized security testing and educational purposes only.

- Only scan domains you own or have explicit permission to test
- Respect rate limits and terms of service of target services
- Comply with all applicable laws and regulations
- The developers are not responsible for misuse of this tool

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- **OWASP Amass**: https://github.com/OWASP/Amass
- **Subfinder**: https://github.com/projectdiscovery/subfinder
- **Assetfinder**: https://github.com/tomnomnom/assetfinder
- **dnscan**: https://github.com/rbsec/dnscan
- **Wappalyzer**: https://github.com/AliasIO/wappalyzer
- **Seclists**: https://github.com/danielmiessler/SecLists

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

**Original Credits to [MON3M-RT](https://github.com/UniShotProject)** - Happy Hunting! 🎯

---
