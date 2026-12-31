# ruff: noqa
"""Which Tools of ours have a parameter that is no plain type? Pages (both languages), READMEs, notebooks, shipped code, tests."""
import ast, json, re, subprocess, collections
files = subprocess.check_output(["git","ls-files"],text=True).split("\n")
def sources(f):
    if f.endswith(".py"): yield open(f).read()
    elif f.endswith(".ipynb"):
        for c in json.load(open(f))["cells"]:
            if c["cell_type"]=="code": yield re.sub(r"^\s*[%!].*$","pass","".join(c["source"]),flags=re.M)
    elif f.endswith(".md"):
        import textwrap
        for b in re.findall(r"^[ \t]*```(?:python|py)\b[^\n]*\n(.*?)^[ \t]*```",open(f).read(),re.S|re.M): yield textwrap.dedent(b)
PLAIN={"str","int","float","bool","list","dict","tuple","set","Any","None","Optional","Union","Literal","bytes","Iterable","object","Annotated","Field"}
def kind(f):
    if f.startswith(("docs/site/zh-tw","README.zhTW")): return "pages zh-TW"
    if f.startswith("docs/site") or f=="README.md" or f=="docs/quickstart-desktop.md": return "pages en"
    if f.startswith("docs/migrations"): return "guides"
    if f.startswith("notebooks"): return "notebooks"
    if f.startswith("cantus/"): return "shipped code"
    if f.startswith("tests/"): return "tests"
N=collections.Counter(); H=collections.defaultdict(list); bad=0; hooks=collections.Counter()
for f in files:
    k=kind(f)
    if not k: continue
    for src in sources(f):
        try: t=ast.parse(src)
        except SyntaxError: bad+= k!="tests"; continue
        fns=[]
        for n in ast.walk(t):
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
                d=[ast.unparse(x) for x in n.decorator_list]
                if any(re.match(r"(cantus\.)?(tool|skill)\b",x) for x in d): fns.append((n,any("hook" in x for x in d)))
            if isinstance(n,ast.ClassDef) and any(re.search(r"\b(Tool|Skill)$",ast.unparse(b)) for b in n.bases): fns+=[(m,False) for m in n.body if isinstance(m,ast.FunctionDef) and m.name=="run"]
        names={ast.unparse(x.args[0]) for x in ast.walk(t) if isinstance(x,ast.Call) and x.args and ast.unparse(x.func) in ("tool","register_tool","register_skill")}
        fns+=[(n,False) for n in ast.walk(t) if isinstance(n,ast.FunctionDef) and n.name in names and not n.decorator_list]
        for n,h in fns:
            N[k]+=1; hooks[k]+=h
            for a in n.args.args+n.args.kwonlyargs:
                if a.annotation and (ids:={x.id for x in ast.walk(a.annotation) if isinstance(x,ast.Name)}-PLAIN): H[k].append(f"{f}: {n.name}({a.arg}: {ast.unparse(a.annotation)})")
print("Tools found:",dict(N),"| with a hook:",dict(hooks),"| blocks that do not parse:",bad)
for k,v in H.items(): print(k,len(v)); [print("   ",x) for x in v]
