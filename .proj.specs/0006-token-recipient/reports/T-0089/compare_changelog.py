"""T-0089, row 9: against a commit, no released section of the CHANGELOG changes and no bullet of another ticket is lost.

usage, from the repository root: .venv/bin/python <this file> <commit of main before this ticket>
"""

import pathlib
import re
import subprocess
import sys

old = subprocess.run(["git", "show", f"{sys.argv[1]}:CHANGELOG.md"], capture_output=True, text=True, check=True).stdout
new = pathlib.Path("CHANGELOG.md").read_text(encoding="utf-8")
CUT, ADDRESS = "## 🐛 [0.7.2]", re.compile(r"^\[#\d+\]: .*\n", re.MULTILINE)
CHANGED = ("- Google Chat 遇到 gRPC", "- **安裝頁改為建議 Python 3.13", "- **Gemini 模型可以搭配", "- Google Chat 連不到 Google", "- **自己寫的 Python 程式")


def bare(line):
    """Without links to the guide of 0.7.3 and without the pull request at the end."""
    line = re.sub(r"（\[[A-Z]\d\]\(docs/migrations/MIGRATION_v0\.7\.2_to_v0\.7\.3\.md#[^)]*\)）", "", line)
    return re.sub(r"。?\(\[#\d+\]\)$", "", line).removesuffix("。")


def problems(new):
    found = []
    if ADDRESS.sub("", old.split(CUT)[1]) != ADDRESS.sub("", new.split(CUT)[1]):
        found.append("a released section differs")
    if missing := set(ADDRESS.findall(old)) - set(ADDRESS.findall(new)):
        found.append(f"addresses are gone: {missing}")
    before, after = ([bare(line) for line in text.split(CUT)[0].splitlines() if line.startswith("- ")] for text in (old, new))
    lost = [line for line in before if line not in after]
    if [line for line in lost if not line.startswith(CHANGED)]:
        found.append(f"lost or changed: {[line[:60] for line in lost]}")
    if not all(any(line.startswith(start) for line in after) for start in CHANGED):
        found.append("one of the bullets that change on purpose is gone")
    order = [after.index(line) for line in before if line in after]
    return found + ([] if order == sorted(order) else ["the order of the old bullets changed"])


print("as it is:", problems(new) or "no problem")
line = next(line for line in new.splitlines() if line.startswith("- **`openai` extra"))
print("mutation, a bullet is out:", problems(new.replace(line + "\n", "")) or "SURVIVED")
print("mutation, a released section changed:", problems(new.replace("0.7.2 是含破壞性變更", "0.7.2 是有破壞性變更")) or "SURVIVED")
