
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

defs=[]
for repo in sorted(os.listdir(f"{BASE}/repos")):
    root=f"{BASE}/repos/{repo}"
    if not os.path.isdir(root): continue
    files=[f for f in glob.glob(root+"/**/*.ts",recursive=True)+glob.glob(root+"/**/*.py",recursive=True)
           if "node_modules" not in f and "__tests__" not in f and "/dist/" not in f
           and ".test." not in f and "/eval-tests/" not in f and "/test_" not in f
           and "/tests/" not in f and "/benchmark" not in f]
    for f in files:
        try: s=open(f,encoding="utf-8",errors="replace").read()
        except: continue
        # --- TS/JS: name:"x", description:"..." in a block with type:"object" ---
        for m in re.finditer(r'name\s*:\s*[\'"]([a-zA-Z0-9_\-\.]{2,80})[\'"]', s):
            blk=find_balanced(s, m.start())
            if not blk or len(blk)>12000: continue
            ds=re.search(r'description\s*:\s*[\'"`]((?:[^\'"`\\]|\\.){10,900})[\'"`]', blk, re.S)
            if not ds: continue
            ann=re.search(r'annotations\s*:\s*(\{[^{}]*\})', blk)
            defs.append({"repo":repo,"name":m.group(1),
                         "desc":" ".join(ds.group(1).replace('\\n',' ').split())[:500],
                         "annotations":ann.group(1) if ann else "",
                         "lang":"ts","src":os.path.relpath(f,root)})
        # --- Python: name="x", description="..." ---
        for m in re.finditer(r'name\s*=\s*[\'"]([a-zA-Z0-9_\-\.]{2,80})[\'"]\s*,?\s*\n?\s*(?:description\s*=\s*)?[\'"]((?:[^\'"\\]|\\.){10,600})[\'"]', s, re.S):
            defs.append({"repo":repo,"name":m.group(1),
                         "desc":" ".join(m.group(2).replace('\\n',' ').split())[:500],
                         "annotations":"","lang":"py","src":os.path.relpath(f,root)})
        # --- Python decorator with docstring ---
        for m in re.finditer(r'@\w+\.tool\([^)]*\)\s*\n\s*(?:async\s+)?def\s+(\w+)\s*\([^)]*\)[^:]*:\s*\n\s*[\'"]{3}((?:[^\\]|\\.){10,600}?)["\']{3}', s, re.S):
            defs.append({"repo":repo,"name":m.group(1),
                         "desc":" ".join(m.group(2).split())[:500],
                         "annotations":"","lang":"py","src":os.path.relpath(f,root)})
# filter junk: names that look like parameter names
JUNK={'keyword','namespace','query','path','name','id','type','title','content','text',
      'value','data','url','method','params','options','description','input','output',
      'mode','format','language','source','target','limit','offset','sort','filter',
      'page','size','count','start','end','from','to','date','time','status','state',
      'version','id','tag','category','author','email','user','user_id','account',
      'key','token','secret','file','filename','dir','directory','host','port',
      'database','table','collection','index','field','column','schema','model',
      'prompt','model','template','view','config','setting','flag','force','dry_run'}
seen={}
for d in defs:
    if d["name"] in JUNK or len(d["name"])<4 or d["name"].isdigit(): continue
    k=(d["repo"],d["name"])
    if k not in seen: seen[k]=d
out=list(seen.values())
json.dump(out, open(f"{BASE}/tool_defs.json","w"), indent=1)
print("TOOL DEFS:", len(out))
from collections import Counter
c=Counter(d["repo"] for d in out)
print(f"repos with tools: {len(c)} | top 12:")
for r,n in c.most_common(12): print(f"   {r:45s} {n}")
print("with annotations:", sum(1 for d in out if d["annotations"]))
print("by lang:", dict(Counter(d["lang"] for d in out)))
