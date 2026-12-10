"""Repair malformed backslash-delimited inline code in PROGRESS_LOG.md."""

from pathlib import Path
import re

path = Path("PROGRESS_LOG.md")
backup = Path("PROGRESS_LOG_before_format_fix.md")

if not path.exists():
    raise FileNotFoundError(f"Missing file: {path}")

if not backup.exists():
    raise FileNotFoundError(
        "Create PROGRESS_LOG_before_format_fix.md before running this script."
    )

text = path.read_text(encoding="utf-8")

# Convert patterns such as \README.md\ or \rho = 0\
# into valid Markdown inline code: `README.md` or `rho = 0`.
fixed, replacements = re.subn(
    r"\\([^\\\r\n]+)\\",
    r"`\1`",
    text,
)

path.write_text(fixed, encoding="utf-8")

print("File updated:", path)
print("Replacements made:", replacements)
print("Backup preserved:", backup)