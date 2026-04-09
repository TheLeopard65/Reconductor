from .base import BaseModule
import dns.resolver
import threading
import queue

class ResolveModule(BaseModule):
    def run(self):
        self.print_status("Resolving subdomains to IP addresses")
        sub_file = self.get_output_path("subdomains.txt")
        if not sub_file.exists():
            self.print_error("subdomains.txt not found. Run merge first.")
            return

        with open(sub_file, 'r') as f: subdomains = [line.strip() for line in f if line.strip()]

        results = {}
        q = queue.Queue()
        for sub in subdomains: q.put(sub)

        lock = threading.Lock()
        def worker():
            resolver = dns.resolver.Resolver()
            resolver.timeout = 3
            resolver.lifetime = 3
            while True:
                try: sub = q.get_nowait()
                except queue.Empty: break
                ips = set()
                try:
                    answers = resolver.resolve(sub, 'A')
                    for ans in answers: ips.add(str(ans))
                except Exception: pass
                if ips:
                    with lock:
                        results[sub] = sorted(ips)
                        self.print_status(f"{sub} +---> {', '.join(ips)}", color='CYAN')
                q.task_done()

        threads = []
        for _ in range(30):
            t = threading.Thread(target=worker)
            t.start()
            threads.append(t)
        q.join()
        for t in threads: t.join()

        out_file = self.get_output_path("ips.txt", module='resolve')
        with open(out_file, 'w') as f:
            for sub, ips in sorted(results.items()):
                f.write(f"{sub}\n")
                for ip in ips: f.write(f"  {ip}\n")
        self.print_status(f"Resolved {len(results)} subdomains +---> {out_file}")
