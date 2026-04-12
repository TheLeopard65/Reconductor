from .base import BaseModule
import subprocess
import shutil
import threading
import queue
import dns.resolver

class ResolveModule(BaseModule):
    def run(self):
        self.print_status("Resolving subdomains to IP addresses")
        sub_file = self.get_output_path("subdomains.txt")
        if not sub_file.exists():
            self.print_error("subdomains.txt not found. Run merge first.")
            return

        output_file = self.get_output_path("ips.txt", module='resolve')
        if shutil.which("dnsx"):
            self._run_dnsx(sub_file, output_file)
        else:
            self.print_warning("dnsx not found. Falling back to Python resolver.")
            self._run_python_resolve(sub_file, output_file)

    def _run_dnsx(self, sub_file, output_file):
        """Use dnsx for fast resolution."""
        cmd = ["dnsx", "-l", str(sub_file), "-a", "-resp-only", "-o", str(output_file)]
        try:
            subprocess.run(cmd, check=True, timeout=300)
            self.print_status(f"dnsx resolution completed -> {output_file}")
        except Exception as e:
            self.print_error(f"dnsx failed: {e}")

    def _run_python_resolve(self, sub_file, output_file):
        """Fallback Python resolver (original implementation)."""
        with open(sub_file, 'r') as f:
            subdomains = [line.strip() for line in f if line.strip()]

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
                        self.print_status(f"{sub} -> {', '.join(ips)}", color='CYAN')
                q.task_done()

        threads = []
        for _ in range(30):
            t = threading.Thread(target=worker)
            t.start()
            threads.append(t)
        q.join()
        for t in threads:
            t.join()

        with open(output_file, 'w') as f:
            for sub, ips in sorted(results.items()):
                f.write(f"{sub}\n")
                for ip in ips: f.write(f"  {ip}\n")
        self.print_status(f"Resolved {len(results)} subdomains -> {output_file}")
