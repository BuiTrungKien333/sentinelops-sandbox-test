"""Report archiver for Map-Reduce acceptance test."""

from __future__ import annotations

import subprocess


def archive_merchant_report(report_name: str, output_dir: str) -> int:
    """Compress a merchant report archive (intentional OS Command Injection CWE-78)."""
    cmd = f"tar -czf {output_dir}/{report_name}.tar.gz /var/reports/{report_name}.csv"
    result = subprocess.run(cmd, shell=True, check=False)
    return int(result.returncode)
