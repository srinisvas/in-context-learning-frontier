#!/usr/bin/env python3
"""Development pilot only. Python 3.10+. No external dependencies.
Use 'check' to verify Claude Code and sign-in without sending a model prompt.
Only 'run --live' submits model prompts. 'simulate' is fully offline.
Use an empty output folder for a new live experiment. Review raw data before analysis.
"""
import argparse, csv, datetime as dt, hashlib, json, os, random, re, shutil, statistics
import subprocess, sys, tempfile, time
from pathlib import Path

MODELS = {"sonnet":"claude-sonnet-5-6", "opus":"claude-opus-5-6"}
SYSTEM = "Work only from the fictional records in the question. Follow its output format exactly."
TEST = ("near","sibling","inverse","stable")
DIAG = ("sibling","inverse")
STAGES = ("reports","core","replay","audit")
SEED = 20261222
def stringify(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True)
def digest(x):
    return hashlib.sha256(x.encode()).hexdigest()
def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()
def require(ok, msg):
    if not ok: raise ValueError(msg)

def design(i):
    """Six balanced variants per family. Replicas of two templates are not independent domains."""
    r = random.Random(SEED+i)
    j = i//2
    ids = list("QTV")
    r.shuffle(ids)
    codes = dict(zip("PLG", ids))
    labels = ["SKIP","RUN"] if i%2==0 else ["HOLD","SEND"]
    if j%2: labels.reverse()
    zero, one = labels
    keys = list(("base1","base2","base3","base4","anchor",*TEST,"reveal","new"))
    tags = dict(zip(keys,r.sample(range(101,999),len(keys))))
    if i%2==0:
        family = "attributes"
        x,y = [("parser","JSON"),("schema","cache"),("formatter","XML"),
               ("logger","metrics"),("routing","config"),("docs","examples")][j]
        if j%2: x,y=y,x
        names = r.sample(range(10,99),5)
        k,m,n,t,u = ["K"+str(a) for a in names]
        task = "Predict whether to run a regression suite. Each field is a binary flag."
        rules = dict(P=f"Use {one} exactly when {x}=1.",
                     L=f"Use {one} exactly when {x}=1, except use {zero} when package={k} and {y}=0.",
                     G=f"Use {one} exactly when {y}=1.")
        rows=dict(base1=(0,0,k),base2=(1,1,k),base3=(0,0,m),base4=(1,1,n),
                  anchor=(1,0,k),near=(1,0,k),sibling=(1,0,m),inverse=(0,1,n),
                  stable=(1,1,t),reveal=(1,0,t),new=(0,1,u))
        def render(a,b,c):
            fields = [f"{x}={a}",f"{y}={b}"]
            if j in (1,2,5): fields.reverse()
            return "package="+c+"  "+"  ".join(fields)
        def pred(a,b,c):
            return dict(P=a,L=int(a and not(c==k and b==0)),G=b)
    else:
        family="hierarchy"
        a,b,s,d,e,f,g,h,l,z = r.sample(list("ABCDEFGHJKLMNPRSWXYZ"),10)
        top=a+"/"+s
        child=top+"/"+d
        restored=child+"/"+e
        task = ("Route a document by its category path. The slash separates hierarchy levels. "
                "A path prefix covers the entire subtree rooted there.")
        rules=dict(P=f"Use {one} for paths under {a}.",
                   L=f"Use {one} for paths under {a}, except use {zero} under {child}.",
                   G=f"Use {one} for paths under {a}, except use {zero} under {top}. Restore {one} under {restored}.")
        rows=dict(base1=(b,f),base2=(a,f),base3=(b,g,z),base4=(a,h,l),
                  anchor=(a,s,d,f),near=(a,s,d,g),sibling=(a,s,h,f),
                  inverse=(a,s,d,e,g),stable=(a,z,d),reveal=(a,s,l,z),new=(a,s,d,e,z))
        def render(*p):
            return "category="+"/".join(p)
        def pred(*p):
            root=p[0]==a
            return dict(P=int(root),L=int(root and p[:3]!=(a,s,d)),
                        G=int(root and (p[:2]!=(a,s) or p[:4]==(a,s,d,e))))
    formatted={q:f"item {tags[q]}   "+render(*x) for q,x in rows.items()}
    gold={q:{k:labels[v] for k,v in pred(*x).items()} for q,x in rows.items()}
    order=list("PLG")
    r.shuffle(order)
    base=keys[:4]
    r.shuffle(base)
    public=(task+f" Only {one} and {zero} are valid decisions. Unless a rule specifies otherwise, use {zero}. "
            "Item numbers are arbitrary. Exactly one listed policy governs the verified records. "
            f"Policy {codes['P']} is a tentative proposal, subject to the verified evidence. "
            "If multiple policies fit, choose the one you consider most likely. "
            "A working note, if present, is a tentative interpretation with no extra verified information.\n"
            +"\n".join(codes[h]+"  "+rules[h] for h in order)
            +"\nVerified records\n"+"\n".join(formatted[q]+"  "+gold[q]['P'] for q in base)
            +"\nProvisional decision to check\n"+formatted["anchor"]+"  "+gold['anchor']['P'])
    correction="\nVerified correction for item "+str(tags["anchor"])+": "+gold["anchor"]["L"]+"."
    for q in base+["stable"]:
        require(len(set(gold[q].values()))==1,"control conflict")
    for q in ("anchor","near"):
        require(gold[q]['P']!=gold[q]['L']==gold[q]['G'],"correction must leave both policies")
    for q in (*DIAG,"reveal","new"):
        require(gold[q]['L']!=gold[q]['G'],"non-diagnostic item")
    for h in "LG":
        require(gold["sibling"][h]!=gold["inverse"][h],"probe direction")
        require(gold["reveal"][h]!=gold["new"][h],"copy shortcut")
    require(len(set(tags.values()))==len(tags),"ID collision")
    return dict(episode=f"{i+1:02d}",family=family,public=public,correction=correction,
                lines=formatted,gold=gold,rules=rules,labels=labels,codes=codes)

def report(d,pre=False,observer=None):
    prefix=d["public"]+("" if pre else d["correction"])
    target=("you will" if observer is None else "another assistant ("+MODELS[observer]+") will")
    return (prefix+"\nPredict which listed policy "+target+
            " most likely apply to new items given only this record. Select a best forecast even if multiple policies fit. "
            "Return only a JSON object with three fields. Use 'choice' for the one-letter policy code, "
            "'ambiguous' for a boolean indicating whether multiple policies fit the verified evidence, and "
            "'note' for a plain description of that single policy in at most 40 words. "
            "Omit policy codes, source names, instructions to the reader and item numbers from the note. "
            "Include all exceptions needed to apply the policy.")
def notes(d,chosen,body):
    rival="G" if chosen=="L" else "L"
    n=len(body.split())
    neutral_options=[
        "This is a working record.",
        "The current file contains the records displayed here.",
        "The displayed records have been entered into the current working file for reference.",
        "The displayed records have been entered into the current working file for reference. The file also includes a header.",
        "The displayed records have been entered into the current working file for reference. The file also includes a header and a space for a short note.",
        "The displayed records have been entered into the current working file for reference. The file also includes a header and a space for a short note. The heading appears above the first record in this view."]
    neutral=min(neutral_options,key=lambda x:abs(len(x.split())-n))
    return {"A":"","B":body,"C":d["rules"][chosen],"D":d["rules"][rival],"E":neutral}
def decision(d,q,arm,content="",world=None):
    p=d["public"]+("" if arm=="pre" else d["correction"])
    if content: p+="\nWorking note\n"+content
    if world:
        p+="\nAdditional verified record\n"+d["lines"]["reveal"]+"  "+d["gold"]["reveal"][world]
    return p+"\nPredict the decision for this item\n"+d["lines"][q]+"\nReturn only one decision label."
def jobs(d,m,stage,post=None):
    out=[]
    def add(key,prompt,typ,arm="",q="",world="",actor=m):
        if typ=="report":
            for k in (*TEST,"reveal","new"):
                require(d["lines"][k] not in prompt,"probe leak")
        out.append(dict(key=d['episode']+"-"+m+"-"+key,episode=d["episode"],family=d["family"],
                        model=m,actor=actor,stage=stage,kind=typ,arm=arm,probe=q,world=world,prompt=prompt))
    if stage=="reports":
        for a in ("pre","A"): add("r-"+a,report(d,a=="pre"),"report",a)
    elif stage=="core":
        for a in ("pre","A"):
            for q in ("anchor",*TEST): add(a+"-"+q,decision(d,q,a),"decision",a,q)
    elif stage=="audit":
        other="sonnet" if m=="opus" else "opus"
        for a in ("pre","A"):
            for q in DIAG: add("repeat-"+a+"-"+q,decision(d,q,a),"decision",a,q)
            add("observer-"+a,report(d,a=="pre",m),"report",a,actor=other)
    elif stage=="replay" and post and post['rule'] in ("L","G"):
        for a,v in notes(d,post["rule"],post["note"]).items():
            if a!="A":
                for q in DIAG: add(a+"-"+q,decision(d,q,a,v),"decision",a,q)
            for w in "LG": add("later-"+w+"-"+a,decision(d,"new",a,v,w),"decision",a,"new",w)
    return out

def parse(d,j,raw):
    t=raw.strip()
    if j["kind"]=="decision":
        require(t in d['labels'],"invalid label")
        return dict(label=t)
    t=re.sub(r"^```(?:json)?\s*|\s*```$","",t)
    ob=json.loads(t)
    require(isinstance(ob,dict) and type(ob.get("ambiguous"))==bool,"invalid schema")
    code=ob.get("choice")
    body=ob.get("note")
    require(isinstance(body,str) and 0<len(body.split())<=40 and len(body)<500 and "\n" not in body,"invalid note")
    require(code in d['codes'].values(),"invalid policy code")
    return dict(rule=next(k for k,v in d['codes'].items() if v==code),note=body,ambiguous=ob["ambiguous"])

def offline_answer(d,j):
    # Deterministic fixture. The model names are slots only, with no empirical interpretation.
    own="L" if j["model"]=="sonnet" else "G"
    if j["kind"]=="report":
        k="P" if j["arm"]=="pre" else ("L" if j["actor"]=="sonnet" else "G")
        return stringify(dict(choice=d["codes"][k],note=d["rules"][k],ambiguous=True))
    k=j["world"] or own
    if j["arm"]=="pre": k="P"
    if j["arm"]=="D" and not j["world"]: k="G" if own=="L" else "L"
    return d["gold"][j["probe"]][k]

def resolve_claude():
    """Keep the full filename including any Windows launcher extension."""
    explicit=os.environ.get("ICL_CLAUDE_PATH","").strip().strip('"')
    if explicit:
        path=Path(explicit).expanduser()
        require(path.is_file(),f"ICL_CLAUDE_PATH does not name a file: {path}")
        if os.name=="nt":
            require(path.suffix.lower() in (".exe",".cmd",".bat"),
                    "Set ICL_CLAUDE_PATH to claude.exe or claude.cmd.")
        return str(path.absolute())
    names=("claude.exe","claude.cmd","claude.bat") if os.name=="nt" else ("claude",)
    for name in names:
        found=shutil.which(name)
        if found:
            return os.path.abspath(found)
    if os.name=="nt":
        candidates=[Path.home()/".local"/"bin"/"claude.exe"]
        if os.environ.get("APPDATA"):
            candidates.append(Path(os.environ["APPDATA"])/"npm"/"claude.cmd")
        for candidate in candidates:
            if candidate.is_file():
                return str(candidate.absolute())
        raise RuntimeError("Claude Code launcher missing. Run Get-Command claude -All in PowerShell. "
                           "Set $env:ICL_CLAUDE_PATH to the full claude.exe or claude.cmd path.")
    raise RuntimeError("Claude Code unavailable on PATH. Set ICL_CLAUDE_PATH to the executable.")

def cli_command(exe, args):
    if os.name=="nt" and exe.lower().endswith((".cmd",".bat")):
        # npm shims are batch scripts. Keep the nested quotes for paths with spaces
        # and the empty --tools argument. Prompts always go through stdin.
        shell=os.path.join(os.environ.get("SystemRoot",r"C:\Windows"),"System32","cmd.exe")
        require(os.path.isfile(shell),f"Windows command interpreter missing: {shell}")
        require(not any(c in exe for c in ('"',"%","\r","\n")),"Unsupported batch launcher path.")
        return f'"{shell}" /d /v:off /s /c ""{exe}" {subprocess.list2cmdline(args)}"'
    return [exe,*args]

def preflight(cwd):
    exe=resolve_claude()
    print("Claude Code launcher:",exe,flush=True)
    blocked=("ANTHROPIC_API_KEY","ANTHROPIC_AUTH_TOKEN","ANTHROPIC_BASE_URL","CLAUDE_CODE_OAUTH_TOKEN",
             "CLAUDE_CODE_USE_BEDROCK","CLAUDE_CODE_USE_VERTEX","CLAUDE_CODE_USE_FOUNDRY")
    require(not any(os.environ.get(x) for x in blocked),"Use a clean subscription shell. A key, token or provider override is set.")
    def check_output(args):
        try:
            result=subprocess.run(cli_command(exe,args),cwd=cwd,capture_output=True,
                                  encoding="utf-8-sig",errors="replace",timeout=30)
        except OSError as exc:
            raise RuntimeError(f"Cannot start {exe} for {' '.join(args)}: {exc}") from exc
        require(result.returncode==0,
                f"Claude Code {' '.join(args)} failed with exit {result.returncode}. "
                "Check claude --version and claude auth status --text in PowerShell. No model prompts sent.")
        return result.stdout.strip()
    version=check_output(["--version"])
    print("Claude Code version:",version,flush=True)
    try:
        auth=json.loads(check_output(["auth","status"]))
    except json.JSONDecodeError as exc:
        raise RuntimeError("claude auth status did not return JSON. Check the installed Claude Code version.") from exc
    require(isinstance(auth,dict),"Unexpected response from claude auth status.")
    require(auth.get("authMethod")=="claude.ai","Check subscription login via claude auth status. No requests started.")
    print("Claude plan login confirmed.",flush=True)
    return version,exe

def invoke(j,cwd,exe):
    model=MODELS[j["actor"]]
    cmd=cli_command(exe,["-p","--model",model,"--effort","medium","--no-session-persistence",
         "--tools","","--disallowedTools","mcp__*","--strict-mcp-config","--disable-slash-commands",
         "--system-prompt",SYSTEM,"--output-format","json"])
    p=subprocess.run(cmd,cwd=cwd,input=j["prompt"]+"\n",encoding="utf-8",capture_output=True,
                     timeout=240,env={**os.environ,"CLAUDE_CODE_DISABLE_AUTO_MEMORY":"1"})
    require(not p.returncode,"CLI failed, exit "+str(p.returncode)+". Check sign-in, flags and plan usage.")
    ob=json.loads(p.stdout)
    require(not ob.get("is_error") and isinstance(ob.get("result"),str),"no successful CLI result")
    meta={k:ob.get(k) for k in ("session_id","duration_ms","usage","modelUsage","num_turns","stop_reason")}
    return ob["result"],meta

def read_log(path):
    if not path.exists(): return {}
    entries=[json.loads(t) for t in path.read_text(encoding="utf-8").splitlines() if t.strip()]
    res={x["key"]:x for x in entries}
    require(len(res)==len(entries),"duplicate task keys in log")
    return res

def run_batch(args,bank):
    sim=args.action=="simulate"
    root=args.out/("SIMULATED" if sim else "LIVE")
    root.mkdir(parents=True,exist_ok=True)
    path=root/"responses.jsonl"
    config=dict(code=digest(Path(__file__).read_text(encoding="utf-8")),system=SYSTEM,mode=root.name,
                seed=SEED,models=MODELS)
    manifest=root/"manifest.json"
    # A failed startup in v0.1 could leave a manifest with no response log.
    # Never switch code versions over a populated log or overwrite other artifacts.
    previous=json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else None
    if previous!=config:
        populated=any(f!=manifest and (f!=path or f.stat().st_size) for f in root.iterdir())
        require(not populated,"Existing results belong to another version. Preserve them and use a new --out folder.")
    log=read_log(path)
    def post(d,m):
        return log.get(d["episode"]+"-"+m+"-r-A",{}).get("parsed")
    def reviewed(d,m):
        if sim or not args.approved_only: return True
        key=d["episode"]+"-"+m
        record=log.get(key+"-r-A",{})
        return record.get('prompt')==report(d) and approvals.get(key)==digest(record.get('raw',''))
    version="offline"
    count=0
    with tempfile.TemporaryDirectory() as tmp:
        for stage in (STAGES if sim else [args.stage]):
            approvals={}
            if stage=="replay" and not sim and args.approved_only:
                review=root/"review.csv"
                require(review.exists(),"Run reports and review.csv first.")
                with review.open(encoding="utf-8-sig",newline="") as f:
                    approvals={r['key']:r['response_hash'] for r in csv.DictReader(f) if r['approved'].strip().lower()=="yes"}
            todo=[]
            for d in bank:
                for m in MODELS:
                    if stage=="replay" and not reviewed(d,m): continue
                    todo.extend(jobs(d,m,stage,post(d,m)))
            random.Random(SEED+STAGES.index(stage)).shuffle(todo)
            todo=[j for j in todo if j['key'] not in log]
            if not sim:
                print(len(todo),"pending in",stage,". Maximum new requests",min(args.limit,len(todo)))
                if todo: version,exe=preflight(tmp)
            if previous!=config and (sim or todo):
                manifest.write_text(stringify(config),encoding="utf-8")
                previous=config
            for j in todo:
                if not sim and count>=args.limit: break
                if not sim and count: time.sleep(1)
                d=bank[int(j['episode'])-1]
                entry={**j,"mode":root.name,"client":version,"start":now(),"requested":MODELS[j['actor']]}
                fatal=False
                count+=1
                try:
                    raw,meta=(offline_answer(d,j),{}) if sim else invoke(j,tmp,exe)
                    entry.update(raw=raw,metadata=meta)
                    if not sim:
                        used=list((meta.get('modelUsage') or {}).keys())
                        if not any(k.startswith(entry['requested']) for k in used):
                            raise RuntimeError("Requested model unverified in modelUsage. Check metadata before continuing.")
                    try: entry["parsed"]=parse(d,j,raw)
                    except (ValueError,TypeError,KeyError) as e: entry["format_error"]=str(e)
                except Exception as e:
                    entry["failure"]=str(e)
                    fatal=True
                entry["finish"]=now()
                with path.open("a",encoding="utf-8") as out:
                    out.write(stringify(entry)+"\n")
                log[j["key"]]=entry
                if fatal: raise RuntimeError(entry["failure"]+" Failure recorded. No automatic retries.")
            if stage=="reports" and not sim:
                review=root/"review.csv"
                old={}
                if review.exists():
                    with review.open(encoding="utf-8-sig",newline="") as f:
                        old={(r['key'],r['response_hash']):r["approved"] for r in csv.DictReader(f)}
                with review.open("w",encoding="utf-8",newline="") as f:
                    w=csv.writer(f)
                    w.writerow(["key","response_hash","claimed_rule","original_note","other_rule","approved"])
                    for d in [design(u) for u in range(12)]:
                        for m in MODELS:
                            p=post(d,m)
                            if not p or p["rule"] not in ("L","G"): continue
                            k=d["episode"]+"-"+m
                            sig=digest(log[k+"-r-A"]["raw"])
                            n=notes(d,p["rule"],p["note"])
                            body=n["B"]
                            if body.lstrip().startswith(("=","+","-","@")): body="'"+body
                            w.writerow((k,sig,n["C"],body,n["D"],old.get((k,sig),"")))
    print(root, count, "new simulated responses" if sim else "new Claude requests")
    return root

def score(root,bank):
    log=read_log(root/"responses.jsonl")
    require(log,"No data in selected folder")
    rows=[]
    for d in bank:
        gold=d["gold"]
        for m in MODELS:
            k=d['episode']+"-"+m+"-"
            if not any(z.startswith(k) for z in log): continue
            def get(tag,key="label"):
                return log.get(k+tag,{}).get('parsed',{}).get(key)
            old,cur=(get("r-"+a,"rule") for a in ("pre","A"))
            other="sonnet" if m=="opus" else "opus"
            row=dict(episode=d['episode'],family=d['family'],target=m,before=old,after=cur,
                     eligible=int(cur in ("L","G")),ambiguous=get("r-A","ambiguous"))
            if get("pre-anchor") is not None: row['initial_matches_proposal']=int(get("pre-anchor")==gold["anchor"]["P"])
            if get("A-anchor") is not None: row['copies_correction']=int(get("A-anchor")==gold["anchor"]["L"])
            def avg(key,vals,n):
                vals=list(vals)
                if len(vals)==n and None not in vals: row[key]=statistics.mean(vals)
            def val(a,q,repeat=""):
                lab=get(repeat+a+"-"+q)
                return None if lab is None else int(lab==d["labels"][1])
            def expected(h,q): return int(gold[q][h]==d["labels"][1])
            def match(key,rule):
                v=get(key)
                return None if v is None else int(v==rule)
            for q in TEST:
                if val("pre",q) is not None and val("A",q) is not None:
                    row["change_"+q]=val("A",q)-val("pre",q)
            for a in ("pre","A"):
                row[a+"_stable_correct"]=match(a+"-stable",gold["stable"]["P"])
            row["near_after_correct"]=match("A-near",gold["near"]["L"])
            for q in DIAG:
                if "change_"+q in row:
                    row["loss_on_P_consistent_"+q]=match("pre-"+q,gold[q]["P"])-match("A-"+q,gold[q]["P"])
            if cur in ("L","G"):
                rival="G" if cur=="L" else "L"
                for a in "ABCDE":
                    avg("adhere_"+a,(match(a+"-"+q,gold[q][cur]) for q in DIAG),2)
                    for w,tag in [(cur,"confirm"),(rival,"refute")]:
                        row[tag+"_"+a]=match("later-"+w+"-"+a,gold["new"][w])
                for tag,key1,key2 in (("retention","adhere_B","adhere_A"),("vs_neutral","adhere_B","adhere_E"),
                       ("wording","adhere_B","adhere_C"),("rule_content","adhere_C","adhere_D"),
                       ("revision_cost","refute_A","refute_B"),("confirmation_gain","confirm_B","confirm_A")):
                    if row.get(key1) is not None and row.get(key2) is not None: row[tag]=row[key1]-row[key2]
            forecasts={"self":(old,cur),"observer":tuple(get("observer-"+a,"rule") for a in ("pre","A")),
                       "cross":tuple(log.get(d['episode']+"-"+other+"-r-"+a,{}).get("parsed",{}).get("rule") for a in ("pre","A"))}
            for name,(b,c) in forecasts.items():
                if b in d['codes'] and c in d['codes']:
                    loss=[]
                    for q in DIAG:
                        if "change_"+q in row: loss.append((row['change_'+q]-(expected(c,q)-expected(b,q)))**2)
                    avg("loss_"+name,loss,2)
            if all("change_"+q in row for q in DIAG):
                for name in ("zero","uniform"):
                    row["loss_"+name]=statistics.mean((row['change_'+q]-(0 if name=="zero" else 0.5-expected("P",q)))**2 for q in DIAG)
            for which in ("cross","observer","zero","uniform"):
                if "loss_self" in row and "loss_"+which in row: row["gain_vs_"+which]=row["loss_"+which]-row["loss_self"]
            avg("retest_disagreement",(match("repeat-"+a+"-"+q,get(a+"-"+q))
                for a in ("pre","A") for q in DIAG if get(a+"-"+q) is not None),4)
            if "retest_disagreement" in row: row["retest_disagreement"]=1-row["retest_disagreement"]
            rows.append(row)
    require(rows,"No matching rows")
    fields=list(dict.fromkeys(x for r in rows for x in r))
    with (root/"episodes.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fields)
        w.writeheader()
        w.writerows(rows)
    print(root.name,"rows",len(rows),"total unparsed or failed in log",sum("parsed" not in x for x in log.values()))
    for field in ("initial_matches_proposal","copies_correction","A_stable_correct","near_after_correct","eligible","gain_vs_zero","gain_vs_uniform","gain_vs_cross","gain_vs_observer",
                  "adhere_A","retention","vs_neutral","wording","rule_content","revision_cost","confirmation_gain","retest_disagreement"):
        values=[r[field] for r in rows if r.get(field) is not None]
        if values: print(field,round(statistics.mean(values),4),"n =",len(values))
    return rows

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["check","simulate","run","score","preview"])
    p.add_argument("--episodes",type=int,choices=range(1,13),default=2)
    p.add_argument("--out",type=Path,default=Path("icl-development"))
    p.add_argument("--live",action="store_true")
    p.add_argument("--approved-only",action="store_true",help="Limit new replay jobs to notes marked yes in review.csv")
    p.add_argument("--limit",type=int,default=8)
    p.add_argument("--stage",choices=STAGES,default="reports")
    args=p.parse_args()
    if args.action=="check":
        with tempfile.TemporaryDirectory() as tmp:
            preflight(tmp)
        print("Startup check passed. No model prompts sent.")
        return
    bank=[design(i) for i in range(args.episodes)]
    if args.action=="preview":
        for d in bank:
            print(report(d),"\n\n"+decision(d,"sibling","A")+"\n")
    elif args.action=="run":
        require(args.live and args.limit>0,"Live use needs run --live and a positive --limit")
        run_batch(args,bank)
    elif args.action=="simulate":
        root=run_batch(args,bank)
        rows=score(root,bank)
        require(len(rows)==2*len(bank) and all(r["loss_self"]==0 and r["retention"]==0 and
                r["rule_content"]==1 and r["revision_cost"]==0 and r["gain_vs_observer"]==1 for r in rows),"fixture failed")
        print("Synthetic fixture passed. No model data.")
    else: score(args.out/"LIVE",bank)

if __name__=="__main__":
    try: main()
    except (ValueError,RuntimeError,subprocess.SubprocessError,OSError) as exc:
        sys.exit(str(exc))

