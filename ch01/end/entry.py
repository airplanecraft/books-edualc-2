"""Select the prepared exercise directory.
Book: Chapter 1, section 1.4
Run: python lab.py test 1.4
"""
from pathlib import Path


# region: select_target
def select_target(binding: Path) -> Path:
    target = Path(binding.read_text(encoding="utf-8").strip())
    if not target.is_absolute() or not (target / "search.py").is_file():
        raise ValueError("Choose a prepared target containing search.py")
    return target.resolve()
# endregion
