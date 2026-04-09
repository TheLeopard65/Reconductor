from .base import BaseModule
import dns.resolver
import dns.exception
import threading
import queue
import time

class BruteforceModule(BaseModule):
    def run(self):
        self.print_status("Starting DNS brute-force enumeration")
        output_file = self.get_output_path("bruteforce.txt", module='bruteforce')

        # Read a wordlist to get the subdomain keywords
        try:
            with open(self.wordlist, 'r') as f: words = [line.strip() for line in f if line.strip()]
        except Exception as e:
            self.print_error(f"Cannot read wordlist: {e}")
            return

        # Prepare queue of (domain, subdomain_prefix)
        q = queue.Queue()
        for domain in self.domains:
            for prefix in words: q.put((domain, prefix))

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
        self.print_status(f"Brute‑force found {len(found)} subdomains +---> {output_file}")
