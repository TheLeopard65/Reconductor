# Reconductor -- An Automated DNS Reconnaissance Tool

Reconductor is a modular, lightweight DNS reconnaissance framework written in **pure Python**. It performs subdomain enumeration via certificate transparency logs (`crt.sh`) and fast, multi‑threaded DNS brute‑forcing, then merges, filters, resolves IP addresses, and optionally detects web technologies with Wappalyzer.

- No system binaries - everything runs on `pip` + Python libraries.  
- Clean, timestamped output directories with module‑specific subfolders.  
- Works locally, in a virtual environment, or inside a Docker container.

---

## Features

- **crt.sh** – passive subdomain gathering from certificate transparency logs.
- **DNS brute‑force** – multi‑threaded DNS lookups using a wordlist (threading, `dnspython`).
- **Merge & filter** – deduplicate results and keep only subdomains belonging to the target domain(s).
- **IP resolution** – resolve A records of all discovered subdomains concurrently.
- **Wappalyzer** – technology detection on live subdomains (HTTP/HTTPS).
- **Organised output** – each scan gets a timestamped folder with:
  - `subdomains.txt` – final, validated subdomain list.
  - `all_subdomains.txt` – raw merged list before filtering.
  - `crtsh/`, `bruteforce/`, `resolve/`, `wappalyzer/` subdirectories with tool‑specific output.
- **Docker support** – ready‑to‑use image, no host dependencies.

---

## Installation

### Local (pip + virtual environment)

```bash
git clone https://github.com/TheLeopard65/reconductor.git
cd reconductor
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Docker

```bash
make build        # builds reconductor:latest
make test         # runs a quick test on scanme.nmap.org
```

---

## Usage

Basic syntax:

```bash
python reconductor.py -d <domain> [options]
```

### Examples

**Full scan (crt.sh + brute‑force + merge):**
```bash
python reconductor.py -d example.com -a
```

**Full scan with IP resolution and technology detection:**
```bash
python reconductor.py -d example.com -a -r --wappalyzer
```

**Run only specific modules:**
```bash
python reconductor.py -d example.com --crtsh --bruteforce --merge
```

**Use a custom wordlist (instead of the default):**
```bash
python reconductor.py -d example.com -w /path/to/wordlist.txt -a
```

**Scan multiple domains from a file:**
```bash
python reconductor.py -l domains.txt -a
```

**Merge an existing subdomain list (`-f`) into the results:**
```bash
python reconductor.py -d example.com --merge -f my_subs.txt
```

---

## Command Line Options

| Option | Description |
|--------|-------------|
| `-d, --domain` | Single target domain |
| `-l, --domlist` | File containing one domain per line |
| `-w, --wordlist` | Custom wordlist path (default: `/usr/share/seclists/...`) |
| `-f, --userfile` | User‑provided subdomain file to merge |
| `-r, --resolve` | Resolve subdomains to IP addresses (after merge) |
| `--wappalyzer` | Run technology detection on merged subdomains |
| `--crtsh` | Run only the crt.sh module |
| `--bruteforce` | Run only the DNS brute‑force module |
| `--merge` | Run only the merge/filter step |
| `--resolve-only` | Run only IP resolution (requires existing `subdomains.txt`) |
| `-a, --all` | Run all core modules (crtsh, bruteforce, merge). Add `-r` and/or `--wappalyzer` to include them. |
| `-h, --help` | Show help |

---

## Output Structure

Each scan creates a timestamped directory inside `output/`:

```
output/
└── scan_2025-04-10_14-30-22-123456/
    ├── config.txt                     # scan parameters
    ├── subdomains.txt                 # ★ main result – valid subdomains
    ├── all_subdomains.txt             # raw merged list (before filtering)
    ├── crtsh/
    │   └── crtsh.txt
    ├── bruteforce/
    │   └── bruteforce.txt
    ├── resolve/
    │   └── ips.txt                    # subdomain → IP mapping
    └── wappalyzer/
        └── wappalyzer.json            # technology detection results
```

---

## Docker Usage

A `Makefile` is provided for convenience:

```bash
make build        # build the Docker image
make test         # run a quick test on scanme.nmap.org
make shell        # start an interactive shell inside the container
make clean        # remove output/ directory contents
```

**Manual Docker run:**

```bash
docker run --rm -v $(pwd)/output:/app/output reconductor:latest -d example.com -a
```

The Docker image includes a bundled wordlist (`/app/wordlist.txt`) and automatically uses it when no `-w` is given.

---

## Requirements

All Python dependencies are listed in `requirements.txt`:

```
python-Wappalyzer
beautifulsoup4
setuptools<81
dnspython
requests
colorama
pyfiglet
lxml
```

Install with:

```bash
pip install -r requirements.txt
```

No system packages (like `amass`, `subfinder`, `dnsx`) are required.

---

## Wordlist Notes

- **Default wordlist (local)**: `/usr/share/seclists/Discovery/DNS/subdomains-top1million-20000.txt`. If missing, install `seclists` (`sudo apt install seclists`) or provide a custom wordlist with `-w`.
- **Docker default**: `/app/wordlist.txt` (bundled inside the image). You can override it with `-w /path/to/your/wordlist.txt` (bind mount the file).

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: No module named 'Wappalyzer'` | Run `pip install python-Wappalyzer` (or `wappalyzer` if you switched). The project currently uses `python-Wappalyzer`. |
| `pkg_resources` error | Install `setuptools<81` – newer versions may break. The requirements file already pins it. |
| Wordlist not found | Either install `seclists` (Kali/Ubuntu) or use `-w` to point to an existing wordlist file. |
| Docker container can't write output | The container runs as user `reconductor` (UID 1000). Ensure the host `output/` directory is writable by your user. |
| DNS brute‑force is slow | Adjust thread count in `modules/bruteforce.py` (default 50). Be respectful of target DNS servers. |

---

## Legal & Ethical Use

> **Important:** Use Reconductor only on domains you own or have explicit written permission to test.
> Unauthorised scanning may violate laws or terms of service. The author is not responsible for misuse.

---

## License

MIT License – see [LICENSE](LICENSE) file.

---

## Acknowledgments

- `crt.sh` for certificate transparency data.
- `dnspython` for DNS resolution.
- `python-Wappalyzer` for technology fingerprinting.
- `SecLists` for wordlists.

---

**Happy hunting – stay legal, stay ethical.** 🐆

--- 
