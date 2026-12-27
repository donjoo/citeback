from chunker import DOCS, clean, split_by_heading

text = (DOCS / "excluding.md").read_text(encoding="utf-8")
for chunk in split_by_heading(clean(text)):
    print("=====", chunk["heading"] or "(no heading)")
    print(chunk["text"][:300])