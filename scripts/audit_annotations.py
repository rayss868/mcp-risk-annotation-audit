
import os, re, json, glob
BASE = os.environ.get("MCP_REPOS_ROOT", "./repos")

def find_balanced(s, start):
    i=s.find("{", start)
    if i<0: return None
    depth=0; j=i
    while j < len(s):
        if s[j]=="{": depth+=1
        elif s[j]=="}":
            depth-=1
            if depth==0: return s[i:j+1]
        j+=1
    return None

# Count: every tool schema block found, and whether it declares annotations.*Hint
stats=[]   # per tool: repo, name, has_annotation_block, hints dict
for repo in sorted(os.listdir(f"{BASE}/repos")):
    root=f"{BASE}/repos/{repo}"
    if not os.path.isdir(root): continue
    files=[f for f in glob.glob(root+"/**/*.ts",recursive=True)+glob.glob(root+"/**/*.js",recursive=True)
           +glob.glob(root+"/**/*.py",recursive=True)
           if "node_modules" not in f and "__tests__" not in f and "/dist/" not in f
           and ".test." not in f and "/eval-tests/" not in f and "/test_" not in f
           and "/tests/" not in f and "/benchmark" not in f and "/.venv/" not in f]
    for f in files:
        try: s=open(f,encoding="utf-8",errors="replace").read()
        except: continue
        # TS: object literal containing name: "..."
        for m in re.finditer(r'name\s*:\s*[\'"]([a-zA-Z0-9_\-\.]{4,60})[\'"]', s):
            blk=find_balanced(s, m.start())
            if not blk or len(blk)>12000: continue
            if 'description' not in blk[:1500]: continue
            hints={}
            am=re.search(r'annotations\s*:\s*(\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\})', blk)
            if am:
                for h,v in re.findall(r'(\w+)\s*:\s*(true|false)', am.group(1)):
                    if 'Hint' in h: hints[h]=v
            stats.append({"repo":repo,"name":m.group(1),"lang":"ts",
                          "has_ann":bool(am),"hints":hints,"src":os.path.relpath(f,root)})
        # Python: @mcp.tool() decorator blocks
        for m in re.finditer(r'@\w+\.tool\((?:[^)]*)\)\s*\n\s*(?:async\s+)?def\s+(\w+)\s*\(', s):
            # annotations may be passed as annotations={...} inside the decorator
            dm=re.search(r'@\w+\.tool\(([^)]*)\)', s[max(0,m.start()-10):m.end()])
            hints={}
            has=False
            if dm:
                am=re.search(r'annotations\s*=\s*(\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\})', dm.group(1))
                if am:
                    has=True
                    for h,v in re.findall(r'[\'"](\w+Hint)[\'"]\s*:\s*(true|false|True|False)', am.group(1)):
                        hints[h]=v.lower()
            stats.append({"repo":repo,"name":m.group(1),"lang":"py",
                          "has_ann":has,"hints":hints,"src":os.path.relpath(f,root)})

# dedupe
seen={}
for st in stats:
    k=(st["repo"],st["name"])
    if k not in seen: seen[k]=st
out=list(seen.values())
json.dump(out, open(f"{BASE}/annotation_audit.json","w"), indent=1)

from collections import Counter
print("TOOL SCHEMAS FOUND:", len(out))
print("by lang:", dict(Counter(x['lang'] for x in out)))
print("with annotations block:", sum(1 for x in out if x['has_ann']))
print("with ANY *Hint:", sum(1 for x in out if x['hints']))
print("hint usage:", dict(Counter(h for x in out for h in x['hints'])))
print("\nby repo (annotation coverage):")
per={}
for x in out:
    p=per.setdefault(x['repo'],[0,0])
    p[0]+=1
    if x['hints']: p[1]+=1
for r,(tot,ann) in sorted(per.items(),key=lambda kv:-kv[1][0])[:14]:
    print(f"   {r.replace('_','/'):44s} {ann:3d}/{tot:3d} tools with hints")
