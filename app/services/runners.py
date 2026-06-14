from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from .paths import SRC_ROOT


def run_test(
    python_exe: str,
    config_path: Path,
    run_dir: Path,
    checkpoint_name: str,
    case_count: str,
    timeout_seconds: int = 3600,
) -> subprocess.CompletedProcess[str]:
    command = [
        python_exe,
        "test.py",
        "--config",
        str(config_path),
        "--run_dir",
        str(run_dir),
    ]
    checkpoint = run_dir / checkpoint_name
    if checkpoint.exists():
        command.extend(["--checkpoint", str(checkpoint)])
    return subprocess.run(
        command,
        cwd=SRC_ROOT,
        input=f"{case_count}\n",
        text=True,
        capture_output=True,
        timeout=timeout_seconds,
    )


def run_infer(
    python_exe: str,
    config_path: Path,
    checkpoint_path: Path,
    case_dir: Path,
    output_path: Path,
    timeout_seconds: int = 1800,
) -> subprocess.CompletedProcess[str]:
    command = [
        python_exe,
        "infer.py",
        "--config",
        str(config_path),
        "--checkpoint",
        str(checkpoint_path),
        "--case_dir",
        str(case_dir),
        "--output",
        str(output_path),
    ]
    return subprocess.run(
        command,
        cwd=SRC_ROOT,
        text=True,
        capture_output=True,
        timeout=timeout_seconds,
    )


def default_python() -> str:
    return sys.executable
