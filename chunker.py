import re
from pathlib import Path

DOCS = Path("data/plausible-docs/docs")

# A line that starts with #, ## or ### followed by a space
HEADING = re.compile(r"^#{1,3} ")


def lines_with_code_flag(text: str):
    """Go through the text line by line and say if each line is inside a code block.

    Code blocks start and end with ```. Inside them, a line like
    "# restart nginx" is a comment, not a heading.
    """
    in_code = False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            in_code = not in_code  # we just entered or left a code block
            yield line, True
        else:
            yield line, in_code


def clean(text: str) -> str:
    """Remove the settings block between the --- lines at the top,
    and the website's own 'import ...' lines."""
    if text.startswith("---\n"):
        parts = text.split("\n---\n", 1)
        if len(parts) == 2:
            text = parts[1]  # keep only what comes after the settings block

    kept = []
    for line, in_code in lines_with_code_flag(text):
        if line.startswith("import ") and not in_code:
            continue  # website code, not help text
        kept.append(line)
    return "\n".join(kept)


def split_by_heading(text: str) -> list[dict]:
    """Start a new chunk at every line beginning with #, ## or ###.
    Return [{"heading": "## Some title", "text": "..."}, ...]"""
    # The first section holds any text that comes before the first heading
    sections = [{"heading": "", "lines": []}]

    for line, in_code in lines_with_code_flag(text):
        if HEADING.match(line) and not in_code:
            sections.append({"heading": line, "lines": []})
        sections[-1]["lines"].append(line)

    chunks = []
    for section in sections:
        body = "\n".join(section["lines"]).strip()
        if body:  # skip empty sections
            chunks.append({"heading": section["heading"], "text": body})
    return chunks


if __name__ == "__main__":
    files = sorted(DOCS.rglob("*.md"))
    total = 0
    for path in files:
        total += len(split_by_heading(clean(path.read_text(encoding="utf-8"))))
    print("files:", len(files), "chunks:", total)