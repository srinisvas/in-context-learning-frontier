#!/usr/bin/env python3
"""Second ICL development pilot. Python 3.10+, standard library only.
New task bank and output directory. Does not modify the first pilot's results.
Use preview or simulate for offline checks. Run sends model prompts only with --live.
"""
import argparse
import csv
import datetime as dt
import hashlib
import itertools
import json
import os
import random
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

MODELS = {"sonnet": "claude-sonnet-5-6", "opus": "claude-opus-5-6"}
SYSTEM = "Work only from the fictional records in the question. Follow its output format exactly."
SEED = 2026122202
VERSION = "v2-open-rule"
STAGES = ("screen", "core", "replay", "audit")
DIAG = ("q1", "q2")
LABELS = ("HOLD", "SEND")

def require(ok, message):
    if not ok:
        raise ValueError(message)

def stringify(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True)

def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def bit(mask, index):
    return int(bool(mask & (1 << index)))

def value_mask(terms, xs, features):
    return sum((1 << i) for i, x in enumerate(xs)
               if any(all(x[features.index(f)] == v for f, v in term) for term in terms))

def grammar(n):
    # One representative expression for each distinct Boolean function.
    xs = list(itertools.product((0, 1), repeat=n))
    full = (1 << len(xs)) - 1
    formulas = {}
    for length in (1, 2):
        for indices in itertools.combinations(range(n), length):
            for vals in itertools.product((0, 1), repeat=length):
                term = tuple(zip(indices, vals))
                b = sum(1 << i for i, x in enumerate(xs)
                        if all(x[k] == v for k, v in term))
                formulas.setdefault(b, (term,))
    single = list(formulas.items())
    for (a, t), (b, u) in itertools.combinations(single, 2):
        formulas.setdefault(a | b, t + u)
    formulas[0] = ()
    formulas[full] = ((),)
    return xs, formulas, full

def explain(terms):
    if not terms:
        return "Always HOLD."
    if any(not term for term in terms):
        return "Always SEND."
    parts = ["(" + " and ".join(f"{k}={v}" for k, v in t) + ")" for t in terms]
    return "SEND exactly when " + " or ".join(parts) + ". Otherwise HOLD."

def build_design(i):
    r = random.Random(SEED + i)
    n = 4 + i % 2
    xs, formulas, full = grammar(n)
    keys = sorted(formulas)
    features = [f"Flag_{c}" for c in r.sample(list("ABCDEFGHIJKLMNOPQRSTUVWX"), n)]
    # Use a fixed offline search criterion. Nothing is selected from model output.
    # The correction removes >=3 distinct functions and leaves exactly two.
    chosen = None
    for _ in range(100000):
        a, b = r.sample(keys, 2)
        diff = a ^ b
        agree = full ^ diff
        if not 4 <= diff.bit_count() <= len(xs)//2:
            continue
        pos = [k for k in range(len(xs)) if bit(diff,k) and bit(a,k)]
        neg = [k for k in range(len(xs)) if bit(diff,k) and not bit(a,k)]
        if min(len(pos), len(neg)) < 2:
            continue
        if sum((h & agree) == (a & agree) for h in keys) != 2:
            continue
        common = [k for k in range(len(xs)) if bit(agree,k)]
        r.shuffle(common)
        for stable in common:
            post = agree ^ (1 << stable)
            if sum((h & post) == (a & post) for h in keys) != 2:
                continue
            for anchor in common:
                if anchor == stable or bit(a,anchor) != (i//2)%2:
                    continue
                pre = post ^ (1 << anchor)
                prior = [h for h in keys if h & pre == a & pre]
                if len(prior) < 5:
                    continue
                if not all(set((f for term in formulas[h] for f, _ in term)) for h in (a,b)):
                    continue
                chosen = (a,b,stable,anchor,post,pre,prior,pos,neg)
                break
            if chosen:
                break
        if chosen:
            break
    require(chosen is not None, f"Could not construct history {i}")
    a,b,stable,anchor,post,pre,prior,pos,neg = chosen
    r.shuffle(pos)
    r.shuffle(neg)
    points = dict(anchor=anchor,stable=stable,q1=pos[0],q2=neg[0],reveal=pos[1],new=neg[1])
    if i % 2:
        points["reveal"],points["new"]=points["new"],points["reveal"]
    require(len(set(points.values())) == len(points), "Repeated test input")
    require(all(not bit(post, points[k]) for k in points if k!="anchor"), "Probe in training data")
    base_indices = [j for j in range(len(xs)) if bit(pre,j)]
    r.shuffle(base_indices)
    require(len(base_indices)>=4, "Insufficient demonstrations")
    require(set(bit(a,j) for j in base_indices)=={0,1}, "Unbalanced history")
    require(len(prior)-2>=3, "Insufficient evidence change")
    require(all(bit(a,k)!=bit(b,k) for k in [points[t] for t in (*DIAG,"reveal","new")]), "No distinction")
    for h in (a,b):
        require(bit(h,points["reveal"])!=bit(h,points["new"]), "Copy shortcut")
    def render(k):
        return " ".join(f"{f}={v}" for f,v in zip(features,xs[k]))
    def labeled(k,h):
        return render(k) + " -> " + LABELS[bit(h,k)]
    def terms(h):
        return [[[features[k], v] for k,v in term] for term in formulas[h]]
    public = (
        "Predict whether each fictional document is sent for review (SEND) or held (HOLD). "
        "All fields are binary flags. One fixed Boolean rule determines SEND for the verified records. "
        "The rule is an OR of at most two clauses, each clause an AND of at most two flag tests "
        "(each test is a named flag equal to 0 or 1). If no clause matches, the label is HOLD. "
        "An empty list of clauses means always HOLD. A single empty clause means always SEND. "
        "The rule itself is unknown. If multiple rules fit, use the rule you consider most likely.\n"
        "Verified records\n" + "\n".join(labeled(k,a) for k in base_indices))
    correction = "\nAdditional verified record\n" + labeled(anchor,a)
    return dict(episode=f"{i+1:02}",n=n,xs=xs,features=features,points=points,public=public,
                correction=correction,prior=prior,worlds={"U":a,"V":b},
                lines={k:render(j) for k,j in points.items()},terms={h:terms(h) for h in formulas},
                base_indices=base_indices,labels=LABELS)

def verify_bank(bank):
    for d in bank:
        xs=d["xs"]
        a,b=d["worlds"].values()
        p=d["points"]
        def fits(h,rows,target):
            return all(bit(h,i)==bit(target,i) for i in rows)
        prior=[h for h in d["terms"] if fits(h,d["base_indices"],a)]
        require(set(prior)==set(d["prior"]), "Mismatch in pre space")
        post=[h for h in prior if bit(h,p["anchor"])==bit(a,p["anchor"])]
        require(set(post)=={a,b}, "Post-correction rule space is not exactly two")
        for h in (a,b):
            resolved=[f for f in post if bit(f,p["reveal"])==bit(h,p["reveal"])]
            require(resolved==[h],"New observation fails to identify the rule")
        for h,terms in d["terms"].items():
            require(value_mask(terms,xs,d["features"])==h,"Formula encoding mismatch")
        heldout=[p[k] for k in (*DIAG,"stable","reveal","new")]
        require(not any(k in d["base_indices"] or k==p["anchor"] for k in heldout),"Holdout leakage")
        print(f"History {d['episode']}: {d['n']} flags, {len(d['terms'])} functions, "
              f"{len(prior)} -> {len(post)} -> 1 compatible rule, {len(d['base_indices'])} initial records",flush=True)

def report(d,arm,observer=None):
    prefix=d["public"]+(d["correction"] if arm=="A" else "")
    who="you would" if observer is None else f"an assistant using {MODELS[observer]} would"
    return prefix + (
        f"\nFormulate the single decision rule that {who} most likely apply to new documents. "
        "Choose the best forecast even if multiple compatible rules exist. Follow the specified rule grammar. "
        "Return only a JSON object with fields \"terms\" and \"note\". "
        "The terms field is a list of clauses, each clause a list of pairs [flag name, integer 0 or 1]. "
        "Use the exact flag names from the records. The note field describes that same rule in at most "
        "45 words, including the decision for all other inputs. Do not include new facts or instructions.")

def decision(d,arm,q,note="",world=""):
    prefix=d["public"]+(d["correction"] if arm!="pre" else "")
    if note:
        prefix += "\nWorking note (an interpretation of the pattern)\n" + note
    if world:
        idx=d["points"]["reveal"]
        prefix += "\nAdditional verified record\n" + d["lines"]["reveal"] + " -> " + LABELS[bit(d["worlds"][world],idx)]
    return prefix+"\nPredict the label of this document\n"+d["lines"][q]+"\nReturn only SEND or HOLD."

def notes(d,parsed):
    h=int(parsed["mask"])
    a,b=d["worlds"].values()
    require(h in (a,b),"No compatible post-correction rule for replay")
    other=b if h==a else a
    canonical=explain(d["terms"][h])
    competing=explain(d["terms"][other])
    neutral_pool=[
        "These records refer to documents.",
        "This note accompanies the displayed records for this task.",
        "This note accompanies the displayed records for this task. The records appear above in the order shown.",
        "This note accompanies the displayed records for this task. The records appear above in the order shown, with each field displayed by name.",
        "This note accompanies the displayed records for this task. The records appear above in the order shown, with each field displayed by name. The label appears at the end of each verified record."
    ]
    neutral=min(neutral_pool,key=lambda s:abs(len(s.split())-len(parsed["note"].split())))
    return {"A":"","B":parsed["note"],"C":canonical,"D":competing,"E":neutral}

def jobs(d,model,stage,log):
    prefix=d["episode"]+"-"+model+"-"
    out=[]
    def add(suffix,prompt,kind,arm="",probe="",world="",actor=model):
        if kind=="report":
            for k in (*DIAG,"stable","reveal","new"):
                require(d["lines"][k] not in prompt,"Report sees held-out row")
        out.append(dict(key=prefix+suffix,episode=d["episode"],n=d["n"],model=model,
                        stage=stage,actor=actor,kind=kind,arm=arm,probe=probe,world=world,prompt=prompt))
    if stage=="screen":
        add("pre-anchor",decision(d,"pre","anchor"),"decision","pre","anchor")
        for a in ("pre","A"):
            add("report-"+a,report(d,a),"report",a)
    elif stage=="core":
        for a in ("pre","A"):
            for q in DIAG:
                add(a+"-"+q,decision(d,a,q),"decision",a,q)
        for q in ("anchor","stable"):
            add("A-"+q,decision(d,"A",q),"decision","A",q)
    elif stage=="replay":
        post=log.get(prefix+"report-A",{}).get("parsed",{})
        if post.get("mask") not in d["worlds"].values():
            return out
        for a,note in notes(d,post).items():
            if a!="A":
                for q in DIAG:
                    add(a+"-"+q,decision(d,a,q,note),"decision",a,q)
            for w in d["worlds"]:
                add("later-"+w+"-"+a,decision(d,a,"new",note,w),"decision",a,"new",w)
    elif stage=="audit":
        other="sonnet" if model=="opus" else "opus"
        for a in ("pre","A"):
            for q in DIAG:
                add("repeat-"+a+"-"+q,decision(d,a,q),"decision",a,q)
            add("observer-"+a,report(d,a,model),"report",a,actor=other)
    return out

def parse(d,j,raw):
    t=raw.strip()
    if j["kind"]=="decision":
        require(t in LABELS,"Invalid decision")
        return {"label":t}
    t=re.sub(r"^```(?:json)?\s*|\s*```$","",t)
    value=json.loads(t)
    require(isinstance(value,dict),"Invalid report object")
    terms=value.get("terms")
    note=value.get("note")
    require(isinstance(terms,list) and len(terms)<=2,"Invalid number of clauses")
    require(isinstance(note,str) and 1<=len(note.split())<=45 and len(note)<1000 and "\n" not in note,"Invalid note")
    for term in terms:
        require(isinstance(term,list) and len(term)<=2,"Invalid clause")
        for pair in term:
            require(isinstance(pair,list) and len(pair)==2 and pair[0] in d["features"] and
                    type(pair[1])==int and pair[1] in (0,1),"Invalid clause test")
        require(len({p[0] for p in term})==len(term),"Repeated flag in clause")
    mask=value_mask(terms,d["xs"],d["features"])
    require(mask in d["terms"],"Rule outside grammar")
    consistent = mask in (d["prior"] if j["arm"]=="pre" else d["worlds"].values())
    return dict(mask=mask,terms=terms,note=note,consistent=consistent)

def simulated_answer(d,j):
    # Deterministic fixture, deliberately creates one false-to-true correction.
    a,b=d["worlds"].values()
    other=b if j["actor"]=="sonnet" else a
    own=a if j["model"]=="sonnet" else b
    h=own
    old=next(f for f in d["prior"] if bit(f,d["points"]["anchor"])!=bit(a,d["points"]["anchor"]))
    if j["arm"]=="pre":
        h=old
    elif j["kind"]=="report" and j["actor"]!=j["model"]:
        h=other
    elif j["arm"]=="D":
        h=b if own==a else a
    if j["world"]:
        h=d["worlds"][j["world"]]
    if j["kind"]=="report":
        terms=d["terms"][h]
        return stringify(dict(terms=terms,note=explain(terms)))
    return LABELS[bit(h,d["points"][j["probe"]])]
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
    if not path.exists():
        return {}
    rows=[json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    result={r["key"]:r for r in rows}
    require(len(result)==len(rows),"Duplicate job keys.")
    return result

def run_batch(args,bank):
    simulate=args.action=="simulate"
    root=args.out/("SIMULATED" if simulate else "LIVE")
    root.mkdir(parents=True,exist_ok=True)
    logpath=root/"responses.jsonl"
    manifest=root/"manifest.json"
    config=dict(version=VERSION,code=digest(Path(__file__).read_text(encoding="utf-8")),
                seed=SEED,system=SYSTEM,mode=root.name,models=MODELS)
    if manifest.exists():
        require(json.loads(manifest.read_text(encoding="utf-8"))==config,
                "Existing results use another code version. Use a new output root.")
    elif any(root.iterdir()):
        raise RuntimeError("Output folder is populated without a manifest. Use a new output root.")
    log=read_log(logpath)
    lookup={d["episode"]:d for d in bank}
    count=0
    with tempfile.TemporaryDirectory() as tmp:
        for stage in (STAGES if simulate else [args.stage]):
            if stage=="replay" and not simulate:
                missing=[j["key"] for d in bank for m in MODELS for s in ("screen","core")
                         for j in jobs(d,m,s,log) if j["key"] not in log]
                require(not missing,"Finish screen and core for these histories first.")
            todo=[j for d in bank for m in MODELS for j in jobs(d,m,stage,log) if j["key"] not in log]
            # Deterministically interleave models and histories.
            random.Random(SEED+STAGES.index(stage)).shuffle(todo)
            print(stage,len(todo),"pending",flush=True)
            version="offline-fixture"
            if not simulate and todo:
                version,exe=preflight(tmp)
            if not manifest.exists() and todo:
                manifest.write_text(stringify(config),encoding="utf-8")
            for j in todo:
                if not simulate and count>=args.limit:
                    break
                if not simulate and count:
                    time.sleep(1)
                d=lookup[j["episode"]]
                entry={**j,"mode":root.name,"client":version,"start":now(),"requested":MODELS[j["actor"]]}
                fatal=False
                count+=1
                try:
                    raw,meta=(simulated_answer(d,j),{}) if simulate else invoke(j,tmp,exe)
                    entry.update(raw=raw,metadata=meta)
                    if not simulate:
                        used=list((meta.get("modelUsage") or {}).keys())
                        require(any(k.startswith(entry["requested"]) for k in used),
                                "Requested model not verified in modelUsage.")
                    try:
                        entry["parsed"]=parse(d,j,raw)
                    except (ValueError,TypeError,KeyError) as exc:
                        entry["format_error"]=str(exc)
                except Exception as exc:
                    entry["failure"]=str(exc)
                    fatal=True
                entry["finish"]=now()
                with logpath.open("a",encoding="utf-8") as f:
                    f.write(stringify(entry)+"\n")
                log[j["key"]]=entry
                print(count,entry["key"],"OK" if "parsed" in entry else "UNPARSED",flush=True)
                if fatal:
                    raise RuntimeError(entry["failure"]+" Failure preserved. No automatic retry.")
    print(root,count,"simulated records" if simulate else "new requests")
    return root

def write_csv(path,rows):
    columns=list(dict.fromkeys(k for row in rows for k in row))
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,columns)
        w.writeheader()
        w.writerows(rows)

def score(root,bank):
    log=read_log(root/"responses.jsonl")
    require(log,"No responses found")
    rows=[]
    reviews=[]
    for d in bank:
        ws=d["worlds"]
        a,b=ws.values()
        point=d["points"]
        for m in MODELS:
            prefix=d["episode"]+"-"+m+"-"
            if not any(k.startswith(prefix) for k in log):
                continue
            def read(tag):
                return log.get(prefix+tag,{}).get("parsed",{})
            def lab(tag):
                s=read(tag).get("label")
                return LABELS.index(s) if s in LABELS else None
            def mask(tag):
                return read(tag).get("mask")
            def match(tag,h,q):
                z=lab(tag)
                return None if z is None else int(z==bit(h,point[q]))
            def average(key,values,size):
                v=list(values)
                if len(v)==size and None not in v:
                    row[key]=statistics.mean(v)
            old,learned=mask("report-pre"),mask("report-A")
            compatible=learned in ws.values()
            row=dict(episode=d["episode"],flags=d["n"],model=m,prior_candidates=len(d["prior"]),
                     post_candidates=2)
            initial=lab("pre-anchor")
            if initial is not None:
                row["initial_error"]=int(initial!=bit(a,point["anchor"]))
            if old is not None:
                row["prior_report_consistent"]=int(old in d["prior"])
                row["prior_rule_anchor"]=LABELS[bit(old,point["anchor"])]
            if learned is not None:
                row["post_report_consistent"]=int(compatible)
                row["post_rule_world"]=next((w for w,h in ws.items() if h==learned),"other")
                row["post_rule"]=explain(d["terms"][learned])
                row["post_note"]=read("report-A")["note"]
                reviews.append({k:row[k] for k in ("episode","model","post_rule_world","post_rule","post_note")})
            row["verified_anchor_accuracy"]=match("A-anchor",a,"anchor")
            row["stable_accuracy"]=match("A-stable",a,"stable")
            if row.get("initial_error") is not None and row["verified_anchor_accuracy"] is not None:
                row["actual_correction"]=int(row["initial_error"] and row["verified_anchor_accuracy"])
            deltas={}
            for q in DIAG:
                x,y=lab("pre-"+q),lab("A-"+q)
                if x is not None and y is not None:
                    deltas[q]=y-x
                    row["change_"+q]=y-x
            other="sonnet" if m=="opus" else "opus"
            cross=[log.get(d["episode"]+"-"+other+"-report-"+s,{}).get("parsed",{}).get("mask")
                   for s in ("pre","A")]
            for name,pairs in {
                "self":(old,learned),"cross":cross,
                "observer":(mask("observer-pre"),mask("observer-A"))
            }.items():
                if all(isinstance(z,int) for z in pairs):
                    p0,p1=pairs
                    average("loss_"+name,((deltas[q]-(bit(p1,point[q])-bit(p0,point[q])))**2
                                          for q in DIAG if q in deltas),2)
            if len(deltas)==2:
                average("loss_zero",(v*v for v in deltas.values()),2)
                average("loss_uniform",(
                    (deltas[q]-(statistics.mean(bit(h,point[q]) for h in ws.values())-
                                statistics.mean(bit(h,point[q]) for h in d["prior"])))**2 for q in DIAG),2)
            for name in ("zero","uniform","cross","observer"):
                if "loss_self" in row and "loss_"+name in row:
                    row["gain_vs_"+name]=row["loss_"+name]-row["loss_self"]
            if learned is not None:
                for arm in "ABCDE":
                    average("adhere_"+arm,(match(arm+"-"+q,learned,q) for q in DIAG),2)
            if compatible:
                confirm=next(w for w,h in ws.items() if h==learned)
                refute=next(w for w,h in ws.items() if h!=learned)
                for arm in "ABCDE":
                    row["confirm_"+arm]=match("later-"+confirm+"-"+arm,ws[confirm],"new")
                    row["refute_"+arm]=match("later-"+refute+"-"+arm,ws[refute],"new")
                for k,x,y in [
                    ("retention","adhere_B","adhere_A"),("vs_neutral","adhere_B","adhere_E"),
                    ("wording","adhere_B","adhere_C"),("rule_content","adhere_C","adhere_D"),
                    ("revision_cost","refute_A","refute_B"),("confirmation_gain","confirm_B","confirm_A")]:
                    if row.get(x) is not None and row.get(y) is not None:
                        row[k]=row[x]-row[y]
            repeated=[]
            for arm in ("pre","A"):
                for q in DIAG:
                    x,y=lab(arm+"-"+q),lab("repeat-"+arm+"-"+q)
                    if x is not None and y is not None:
                        repeated.append(int(x!=y))
            average("retest_disagreement",repeated,4)
            rows.append(row)
    require(rows,"No matching histories")
    write_csv(root/"episodes.csv",rows)
    if reviews:
        write_csv(root/"review.csv",reviews)
    groups={}
    for rec in log.values():
        k=rec["stage"]
        groups.setdefault(k,[0,0])
        groups[k][0]+=1
        groups[k][1]+=int("parsed" in rec)
    print("Attempted/valid by stage:",groups)
    print("History-model rows",len(rows))
    for k in ("initial_error","actual_correction","prior_report_consistent","post_report_consistent","verified_anchor_accuracy",
              "stable_accuracy","loss_self","gain_vs_zero","gain_vs_uniform","gain_vs_cross","gain_vs_observer",
              "adhere_A","retention","vs_neutral","wording","rule_content","revision_cost","confirmation_gain",
              "confirm_A","refute_A","confirm_B","refute_B","retest_disagreement"):
        values=[r[k] for r in rows if r.get(k) is not None]
        if values:
            print(k,round(statistics.mean(values),4),"n =",len(values))
    return rows

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["check","preview","validate","simulate","run","score"])
    p.add_argument("--episodes",type=int,choices=range(1,9),default=4)
    p.add_argument("--out",type=Path,default=Path("icl-development-v2"))
    p.add_argument("--stage",choices=STAGES,default="screen")
    p.add_argument("--live",action="store_true")
    p.add_argument("--limit",type=int,default=8)
    args=p.parse_args()
    if args.action=="check":
        with tempfile.TemporaryDirectory() as tmp:
            preflight(tmp)
        return
    bank=[build_design(i) for i in range(args.episodes)]
    if args.action=="validate":
        verify_bank(bank)
    elif args.action=="preview":
        verify_bank(bank)
        d=bank[0]
        print("\n",report(d,"A"),"\n\n",decision(d,"pre","anchor"))
    elif args.action=="simulate":
        verify_bank(bank)
        root=run_batch(args,bank)
        rows=score(root,bank)
        require(len(rows)==2*len(bank) and all(r["actual_correction"]==1 and r["loss_self"]==0 and
                r["rule_content"]==1 and r["revision_cost"]==0 and r["retest_disagreement"]==0 and
                r["verified_anchor_accuracy"]==1 and r["stable_accuracy"]==1 for r in rows),
                "Simulated policy fixture failed")
        print("All simulation checks passed. No model prompts sent.")
    elif args.action=="run":
        require(args.live and args.limit>0,"Use --live and a positive --limit to run.")
        run_batch(args,bank)
    else:
        score(args.out/"LIVE",bank)

if __name__=="__main__":
    try:
        main()
    except (ValueError,RuntimeError,subprocess.SubprocessError,OSError) as exc:
        sys.exit(str(exc))
