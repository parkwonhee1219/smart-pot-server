import subprocess

def run_chip_tool(cmd:str, timeout=40) :
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    if p.returncode != 0:
        raise RuntimeError(f"[chip-tool error {p.returncode}] {p.stderr.strip()}")

    return p.stdout