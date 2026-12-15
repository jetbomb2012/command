#!/usr/bin/env python3
"""Phase 4 Codex candidate static gate. Not an execution sandbox."""
import ast, hashlib, json, pathlib, sys

def validate(source):
    if len(source.encode("utf-8")) > 8192: raise ValueError("SOURCE_TOO_LARGE")
    tree=ast.parse(source)
    if len(tree.body)!=1 or not isinstance(tree.body[0],ast.FunctionDef): raise ValueError("ONE_FUNCTION_REQUIRED")
    fn=tree.body[0]
    if fn.name!="summarize_issues" or [x.arg for x in fn.args.args]!=["records"] or fn.decorator_list: raise ValueError("BAD_SIGNATURE")
    calls={"set","len","dict","sorted","int","str","enumerate"}
    methods={"add","get","items","sort"}
    banned=(ast.Import,ast.ImportFrom,ast.Global,ast.Nonlocal,ast.ClassDef,ast.AsyncFunctionDef,ast.Lambda,ast.With,ast.AsyncWith,ast.Try,ast.Raise,ast.Delete,ast.Yield,ast.YieldFrom,ast.Await,ast.NamedExpr,ast.Match,ast.While)
    for n in ast.walk(tree):
        if isinstance(n,banned): raise ValueError("UNSUPPORTED_NODE_"+type(n).__name__)
        if isinstance(n,ast.Call):
            f=n.func
            if isinstance(f,ast.Name) and f.id in calls: continue
            if isinstance(f,ast.Attribute) and f.attr in methods: continue
            raise ValueError("UNSAFE_CALL")
        if isinstance(n,ast.Attribute) and n.attr not in methods: raise ValueError("UNSAFE_ATTRIBUTE")
        if isinstance(n,ast.Name) and n.id.startswith("__"): raise ValueError("DUNDER_BLOCKED")
    return hashlib.sha256(source.encode("utf-8")).hexdigest()

def execute(*_args, **_kwargs):
    raise RuntimeError("BLOCKED_OS_SANDBOX_NOT_IMPLEMENTED")

if __name__=="__main__":
    path=pathlib.Path(sys.argv[1])
    if not path.is_file() or path.is_symlink(): raise SystemExit("INVALID_SOURCE")
    print(json.dumps({"status":"SOURCE_AST_PASS","sha256":validate(path.read_text(encoding="utf-8")),"execution":"NOT_RUN","github_posted":False}))
