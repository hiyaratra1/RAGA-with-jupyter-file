import nbformat as nbf
import glob
import os

exclude = {
    "merge_notebooks.py",
    "combined.ipynb",
    "evaluation.ipynb",   # if it exists elsewhere, it'll be merged separately below
    ".env",               # never embed secrets
}

def read_file_safely(path):
    """Try multiple encodings until one works cleanly."""
    for enc in ["utf-8", "utf-16", "cp1252", "latin-1"]:
        try:
            with open(path, "r", encoding=enc) as file:
                return file.read()
        except (UnicodeError, UnicodeDecodeError):
            continue
    with open(path, "r", encoding="utf-8", errors="ignore") as file:
        return file.read()

files = sorted(
    f for f in glob.glob("*") + glob.glob(".*")
    if os.path.isfile(f) and f not in exclude
)

nb = nbf.v4.new_notebook()
cells = []

for f in files:
    ext = os.path.splitext(f)[1].lower()

    if ext == ".py":
        content = read_file_safely(f)
        cells.append(nbf.v4.new_markdown_cell(f"## {f}"))
        cells.append(nbf.v4.new_code_cell(content))

    elif ext in [".md", ".txt", ".json", ".yaml", ".yml", ".csv", ".cfg", ".ini"] or f in [".gitignore", "CNAME"]:
        content = read_file_safely(f)
        cells.append(nbf.v4.new_markdown_cell(f"## {f}\n\n```\n{content}\n```"))

    else:
        cells.append(nbf.v4.new_markdown_cell(f"## {f}\n\n*Binary or unsupported file type — not embedded. Located at: `{f}`*"))

if os.path.isfile("evaluation.ipynb"):
    with open("evaluation.ipynb", "r", encoding="utf-8") as f:
        eval_nb = nbf.read(f, as_version=4)
    cells.append(nbf.v4.new_markdown_cell("## evaluation.ipynb (merged below)"))
    cells.extend(eval_nb.cells)
    print("Merged evaluation.ipynb's cells into combined.ipynb")
else:
    print("evaluation.ipynb not found in this folder — skipped")

nb['cells'] = cells

with open("combined.ipynb", "w", encoding="utf-8") as out:
    nbf.write(nb, out)

print("Done! Created combined.ipynb")
print(f"Processed {len(files)} standalone files: {files}")
print(f"Excluded: {exclude}")