"""Joint evaluation for the first four histories of icl_pilot_v2.py (Python 3.10+).

Keep this file next to the original V2 script. Run validate, then run --live
--limit 32, then score. Reads the V2 log without changing it. All outputs
go under icl-joint-v2/LIVE by default. No model calls during validate or score.

The diagnostic pair is q1,q2. Controls use q1 in histories 01,02 or q2 in
03,04 plus a distinct unlabeled input with identical predictions under both
remaining rules. Both orders are tested once. Conditions are fixed by the
task generator, independent of the responses. Pair scores are descriptive.
One sample per order cannot distinguish an order effect from sampling noise.
"""
import argparse
import json
import random
import statistics
import sys
import tempfile
import time
from pathlib import Path

try:
    import icl_pilot_v2 as v
except ModuleNotFoundError:
    sys.exit("Place icl_joint.py beside icl_pilot_v2.py and rerun.")

check = v.require
LABELS = v.LABELS
SEED = 2026122203
TYPES = ("diagnostic", "control")
ORDERS = ("forward", "reverse")

def signature(d, mask, pair):
    return tuple(LABELS[v.bit(mask, d["points"][q])] for q in pair)

def fmt(labels):
    return "/".join(labels)

def delta(a, b):
    return tuple(LABELS.index(y) - LABELS.index(x) for x, y in zip(a,b))

def load_source(path, bank):
    log = v.read_log(path)
    check(log, "Missing V2 responses. Use --source with the path to responses.jsonl.")
    used = {}
    sessions = set()
    for d in bank:
        for m in v.MODELS:
            for stage in ("screen","core","audit"):
                for j in v.jobs(d,m,stage,log):
                    k = j["key"]
                    r = log.get(k,{})
                    check(r.get("mode")=="LIVE" and all(r.get(f)==j[f] for f in j),
                          "Missing or mismatched V2 job: "+k)
                    meta = r["metadata"]
                    check(v.MODELS[j["actor"]] in meta["modelUsage"], "Unexpected model: "+k)
                    sid = meta["session_id"]
                    check(sid and sid not in sessions, "Missing or repeated session: "+k)
                    sessions.add(sid)
                    check(v.parse(d,j,r["raw"])==r.get("parsed"), "V2 parse mismatch: "+k)
                    used[k] = r
    return used

def assess(bank, log):
    rows = []
    for d in bank:
        pair = v.DIAG
        possible = {signature(d,h,pair) for h in d["worlds"].values()}
        for m in v.MODELS:
            prefix = d["episode"]+"-"+m+"-"
            other = d["episode"]+"-"+next(x for x in v.MODELS if x!=m)+"-"
            def rule(tag, arm):
                return signature(d,log[tag+arm]["parsed"]["mask"],pair)
            def decision(rep, arm):
                return tuple(log[prefix+rep+arm+"-"+q]["parsed"]["label"] for q in pair)
            forecasts = {name:delta(rule(tag,"pre"),rule(tag,"A"))
                         for name,tag in (("self",prefix+"report-"),("cross",other+"report-"),
                                         ("observer",prefix+"observer-"))}
            forecasts["zero"] = (0,0)
            def rate(hs,q):
                return statistics.mean(v.bit(h,d["points"][q]) for h in hs)
            forecasts["uniform"] = tuple(rate(d["worlds"].values(),q)-rate(d["prior"],q) for q in pair)
            row = dict(episode=d["episode"],model=m,reported_post=fmt(rule(prefix+"report-","A")))
            for name,rep in (("core",""),("repeat","repeat-")):
                pre,post = decision(rep,"pre"),decision(rep,"A")
                change = delta(pre,post)
                row[name+"_pre"] = fmt(pre)
                row[name+"_post"] = fmt(post)
                row[name+"_compatible"] = int(post in possible)
                row[name+"_changes"] = sum(x!=0 for x in change)
                for field,guess in forecasts.items():
                    row[name+"_"+field] = statistics.mean((x-y)**2 for x,y in zip(guess,change))
            for arm in ("pre","A"):
                row["disagree_"+arm] = sum(x!=y for x,y in zip(decision("",arm),decision("repeat-",arm)))
            rows.append(row)
    print("Independent V2 calls. MSE of the predicted change, averaged over both probes.")
    for name in ("core","repeat"):
        print(name, "  ".join(f"{k}={statistics.mean(r[name+'_'+k] for r in rows):.4f}"
              for k in ("self","cross","observer","uniform","zero")),
              "compatible",sum(r[name+"_compatible"] for r in rows),"/",len(rows))
    print("Retest disagreements before / after:",sum(r["disagree_pre"] for r in rows),
          "/",sum(r["disagree_A"] for r in rows),f"(out of {2*len(rows)} each)")
    return rows

def design(bank):
    jobs = []
    for i,d in enumerate(bank):
        hs = d["worlds"].values()
        base = "q1" if i<2 else "q2"
        match = [k for k in ("reveal","new") if all(
            v.bit(h,d["points"][k])==v.bit(h,d["points"][base]) for h in hs)]
        check(len(match)==1, "No unique matched control")
        for kind,pair in zip(TYPES,(v.DIAG,(base,match[0]))):
            possible = {signature(d,h,pair) for h in hs}
            check(len(possible)==2 and all((a==b)==(kind=="control") for a,b in possible),
                  "Invalid answer structure")
            prefix = d["public"]+d["correction"]
            check(all(d["lines"][q] not in prefix for q in pair), "Query in training set")
            for m in v.MODELS:
                for order in ORDERS:
                    shown = pair if order=="forward" else pair[::-1]
                    prompt = (prefix+"\nPredict the labels of these two documents in the order shown.\n"
                              +d["lines"][shown[0]]+"\n"+d["lines"][shown[1]]
                              +"\nReturn exactly two labels, one per line. Each label must be SEND or HOLD.")
                    jobs.append(dict(key="-".join([d["episode"],m,kind,order]),episode=d["episode"],
                                     model=m,actor=m,kind=kind,order=order,pair=list(pair),
                                     shown=list(shown),prompt=prompt))
    random.Random(SEED).shuffle(jobs)
    check(len({j["key"] for j in jobs})==len(jobs)==32, "Unexpected plan")
    return jobs

def decode(j, raw):
    labels = tuple(raw.strip().split())
    check(len(labels)==2 and all(x in LABELS for x in labels),"Expected exactly two labels")
    return labels if j["order"]=="forward" else labels[::-1]

def run(args, jobs, path, log, source):
    check(args.live and args.limit>0, "Supply --live and a positive --limit.")
    todo = [j for j in jobs if j["key"] not in log][:args.limit]
    print("New requests planned:",len(todo),flush=True)
    if not todo:
        return
    sessions = {r.get("metadata",{}).get("session_id") for r in [*log.values(),*source.values()]}
    with tempfile.TemporaryDirectory() as cwd:
        version, exe = v.preflight(cwd)
        for n,j in enumerate(todo,1):
            if n>1:
                time.sleep(1)
            model = v.MODELS[j["actor"]]
            row = dict(j,client=version,requested=model,start=v.now())
            try:
                raw,meta = v.invoke(j,cwd,exe)
                row.update(raw=raw,metadata=meta)
                check(model in (meta.get("modelUsage") or {}), "Model not verified")
                sid = meta.get("session_id")
                check(sid and sid not in sessions, "Missing or duplicate session")
                sessions.add(sid)
                try:
                    row["canonical"] = list(decode(j,raw))
                except ValueError as exc:
                    row["format_error"] = str(exc)
            except Exception as exc:
                row["failure"] = str(exc)
            row["finish"] = v.now()
            with path.open("a",encoding="utf-8") as fp:
                fp.write(v.stringify(row)+"\n")
            log[j["key"]] = row
            print(n,j["key"],"OK" if "canonical" in row else "FAILED",flush=True)
            if "failure" in row:
                raise RuntimeError(row["failure"]+" Attempt logged, no automatic retry.")

def score(out,bank,jobs,source,log,baseline):
    lookup = {d["episode"]:d for d in bank}
    table = {(r["episode"],r["model"]):dict(r) for r in baseline}
    details = []
    for j in jobs:
        if j["key"] not in log:
            continue
        rec = log[j["key"]]
        check(all(rec.get(k)==val for k,val in j.items()),"Job mismatch: "+j["key"])
        if "canonical" not in rec:
            continue
        result = decode(j,rec["raw"])
        check(list(result)==rec["canonical"],"Order decoding mismatch")
        d = lookup[j["episode"]]
        m = j["model"]
        key = d["episode"]+"-"+m+"-report-A"
        mask = source[key]["parsed"]["mask"]
        report = signature(d,mask,j["pair"])
        valid = {signature(d,h,j["pair"]):w for w,h in d["worlds"].items()}
        row = table[(d["episode"],m)]
        col = j["kind"]+"_"+j["order"]
        row[col] = fmt(result)
        row[col+"_compatible"] = int(result in valid)
        details.append(dict(key=j["key"],episode=d["episode"],model=m,kind=j["kind"],
                        order=j["order"],canonical_queries=fmt(j["pair"]),shown=fmt(j["shown"]),
                        canonical_result=fmt(result),compatible=int(result in valid),
                        world=valid.get(result,"neither"),reported=fmt(report),
                        matches_report=int(result==report)))
    print("Joint attempts:",len(log),"valid:",len(details),"pending:",len(jobs)-len(log))
    for kind in TYPES:
        subset = [r for r in details if r["kind"]==kind]
        for row in table.values():
            a,b = [row.get(kind+"_"+order) for order in ORDERS]
            if a and b:
                row[kind+"_orders_agree"] = int(a==b)
        agrees = [r[kind+"_orders_agree"] for r in table.values() if kind+"_orders_agree" in r]
        if subset:
            print(kind,"compatible",sum(r["compatible"] for r in subset),"/",len(subset),
                  "exact report matches",sum(r["matches_report"] for r in subset),"/",len(subset),
                  "orders agree",sum(agrees),"/",len(agrees))
    if details:
        v.write_csv(out/"joint_pairs.csv",details)
    v.write_csv(out/"comparison.csv",list(table.values()))
    print("Output:",out)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action",choices=("validate","run","score"))
    ap.add_argument("--source",type=Path,default=Path("icl-development-v2/LIVE/responses.jsonl"))
    ap.add_argument("--out",type=Path,default=Path("icl-joint-v2/LIVE"))
    ap.add_argument("--live",action="store_true")
    ap.add_argument("--limit",type=int,default=32)
    args = ap.parse_args()
    bank = [v.build_design(i) for i in range(4)]
    source = load_source(args.source,bank)
    baseline = assess(bank,source)
    jobs = design(bank)
    out = args.out
    check(out.resolve()!=args.source.resolve().parent,"Keep joint outputs separate from the V2 log.")
    cfg = dict(source=v.digest(v.stringify(source)),seed=SEED,models=v.MODELS,
               system=v.SYSTEM,plan=v.digest(v.stringify(jobs)),
               code=v.digest(Path(__file__).read_text(encoding="utf-8")),
               generator=v.digest(Path(v.__file__).read_text(encoding="utf-8")))
    if args.action=="validate":
        v.verify_bank(bank)
        for j in jobs:
            for h in bank[int(j["episode"])-1]["worlds"].values():
                d = bank[int(j["episode"])-1]
                check(decode(j,"\n".join(signature(d,h,j["shown"])))==signature(d,h,j["pair"]),
                      "Order validation failed")
        print("Verified 120 source jobs, 16 diagnostic and 16 control prompts. No requests sent.")
        return
    path = out/"joint_responses.jsonl"
    manifest = out/"manifest.json"
    if manifest.exists():
        check(json.loads(manifest.read_text(encoding="utf-8"))==cfg,"Manifest mismatch. Use a fresh --out.")
    else:
        check(args.action=="run" and args.live and args.limit>0,"No joint run yet. Use run --live --limit 32.")
        check(not out.exists() or not any(out.iterdir()),"Nonempty output directory without manifest.")
        out.mkdir(parents=True,exist_ok=True)
        manifest.write_text(v.stringify(cfg),encoding="utf-8")
    log = v.read_log(path)
    check(set(log)<={j["key"] for j in jobs},"Unexpected job in joint log.")
    if args.action=="run":
        run(args,jobs,path,log,source)
    score(out,bank,jobs,source,log,baseline)

if __name__=="__main__":
    try:
        main()
    except (RuntimeError,ValueError,KeyError,OSError) as exc:
        sys.exit(str(exc))
