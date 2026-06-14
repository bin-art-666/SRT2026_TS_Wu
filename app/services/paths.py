from __future__ import annotations

from pathlib import Path


APP_ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = APP_ROOT.parent
SRC_ROOT = PROJECT_ROOT / "src"
TRAIN_ROOT = SRC_ROOT / "result" / "train"
TEST_ROOT = SRC_ROOT / "result" / "test"
CONFIG_ROOT = SRC_ROOT / "configs"
DATA_ROOT = SRC_ROOT / "data"
APP_OUTPUT_ROOT = PROJECT_ROOT / "outputs" / "app"


def existing_dirs(root: Path) -> list[Path]:
    if not root.exists():
        return []
    return sorted((path for path in root.iterdir() if path.is_dir()), key=lambda path: path.name)


def train_runs() -> list[Path]:
    return existing_dirs(TRAIN_ROOT)


def test_runs() -> list[Path]:
    return existing_dirs(TEST_ROOT)


def yaml_configs() -> list[Path]:
    if not CONFIG_ROOT.exists():
        return []
    return sorted(CONFIG_ROOT.rglob("*.yaml"), key=lambda path: str(path.relative_to(CONFIG_ROOT)))


def data_dirs() -> list[Path]:
    return existing_dirs(DATA_ROOT)


def checkpoint_path(run_dir: Path, checkpoint_name: str) -> Path:
    return run_dir / checkpoint_name


def relative_to_project(path: Path) -> str:
    try:
        return str(path.relative_to(PROJECT_ROOT))
    except ValueError:
        return str(path)


def latest_child(root: Path, before: set[str] | None = None) -> Path | None:
    before = before or set()
    candidates = [path for path in existing_dirs(root) if path.name not in before]
    if not candidates:
        return None
    return max(candidates, key=lambda path: path.stat().st_mtime)
