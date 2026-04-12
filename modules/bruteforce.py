from .base import BaseModule
import subprocess
import shutil
import threading
import queue
import dns.resolver
import dns.exception

class BruteforceModule(BaseModule):
    def run(self):
        self.print_status("Starting DNS brute-force enumeration")
        output_file = self.get_output_path("bruteforce.txt", module='bruteforce')

        # Prefer dnscan if available
        if shutil.which("dnscan"): self._run_dnscan(output_file)
        else:
            self.print_warning("dnscan not found. Falling back to Python DNS brute-force.")
            self._run_python_bruteforce(output_file)

    def _run_dnscan(self, output_file):
        """Use dnscan for dictionary attack."""
        for domain in self.domains:
            cmd = ["dnscan", "-d", domain, "-w", self.wordlist, "-o", str(output_file)]
            try:
                subprocess.run(cmd, check=True, timeout=600)
                self.print_status(f"dnscan completed for {domain}")
            except subprocess.TimeoutExpired:
                self.print_error(f"dnscan timed out for {domain}")
            except subprocess.CalledProcessError as e:
                self.print_error(f"dnscan failed for {domain}: {e}")
        output_file.touch()
        self.print_status(f"Brute-force output saved to {output_file}")

    def _run_python_bruteforce(self, output_file):
        """Fallback Python resolver‑based brute‑force (original implementation)."""
        try:
            with open(self.wordlist, 'r') as f:
                words = [line.strip() for line in f if line.strip()]
        except Exception as e:
            self.print_error(f"Cannot read wordlist: {e}")
            return

        q = queue.Queue()
        for domain in self.domains:
            for prefix in words:
                q.put((domain, prefix))

        found = set()
        lock = threading.Lock()

        def worker():
            resolver = dns.resolver.Resolver()
            resolver.timeout = 2
            resolver.lifetime = 2
            while True:
                try: domain, prefix = q.get_nowait()
                except queue.Empty: break
                full = f"{prefix}.{domain}"
                try:
                    answers = resolver.resolve(full, 'A')
                    if answers:
                        with lock:
                            found.add(full)
                            self.print_status(f"Found: {full}", color='CYAN')
                except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.exception.Timeout): pass
                except Exception: pass
                q.task_done()

        threads = []
        num_threads = min(50, len(words) * len(self.domains))
        for _ in range(num_threads):
            t = threading.Thread(target=worker)
            t.start()
            threads.append(t)
        q.join()
        for t in threads: t.join()

        with open(output_file, 'w') as f:
            for sub in sorted(found): f.write(f"{sub}\n")
        self.print_status(f"Python brute‑force found {len(found)} subdomains -> {output_file}")
