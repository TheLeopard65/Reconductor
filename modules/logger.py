from datetime import datetime

def log_config(output_dir, domains, wordlist, args):
    config_file = output_dir / "config.txt"
    enabled_modules = []

    if args.all:
        enabled_modules = ["crtsh", "amass", "subfinder", "assetfinder", "bruteforce", "merge"]
        if args.resolve: enabled_modules.append("resolve")
        if args.wappalyzer: enabled_modules.append("wappalyzer")
    else:
        if args.crtsh: enabled_modules.append("crtsh")
        if args.amass: enabled_modules.append("amass")
        if args.subfinder: enabled_modules.append("subfinder")
        if args.assetfinder: enabled_modules.append("assetfinder")
        if args.bruteforce: enabled_modules.append("bruteforce")
        if args.merge: enabled_modules.append("merge")
        if args.resolve_only: enabled_modules.append("resolve")
        if args.wappalyzer: enabled_modules.append("wappalyzer")

    lines = [
        "###################################################",
        f"Scan Start time: {datetime.now()}",
        f"Target Domains: {', '.join(domains)}",
        f"Specified Wordlist: {wordlist}",
        f"Output Directory: {output_dir}",
        f"Subdomains File: {args.userfile or 'None'}",
        f"DNS Resolution: {'Enabled' if (args.resolve or args.resolve_only) else 'Disabled'}",
        "###################################################",
        "Modules Enabled for Scan:",
        *([f"  - {m}" for m in enabled_modules] if enabled_modules else ["  - None"]),
        "###################################################",
        "",
    ]

    with open(config_file, 'w') as f: f.write("\n".join(lines))
    return config_file
