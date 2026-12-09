"""Audit published AE results without training, inference or dataset access."""
import argparse
import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

RUNS = {
    "Quick": "Автоподбор для 6 моделей",
    "Standard": "Автоподбор параметров 6 моделей стандарт",
    "Deep": "Автоподбор L32 L128 Deep",
}
EXPECTED = {"Quick": {8,16,32,64,128,256}, "Standard": {8,16,32,64,128,256}, "Deep": {32,128}}
BINS = (100, 500, 1000, 5000, 10000)

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def write_csv(path, rows):
    if not rows:
        raise ValueError(f"Empty output: {path}")
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def ratio(a,b):
    return a/b if b else None

def scores(tp,fp,fn):
    return dict(precision=ratio(tp,tp+fp), recall=ratio(tp,tp+fn),
                f1=ratio(2*tp,2*tp+fp+fn), f2=ratio(5*tp,5*tp+fp+4*fn))

def check(condition, message):
    if not condition:
        raise ValueError(message)

def close(actual, expected, context):
    check(expected is not None and math.isclose(float(actual),expected,rel_tol=1e-8,abs_tol=1e-8),context)

def area_bin(n):
    for bound in BINS:
        if n < bound:
            return f"<{bound}" if bound == BINS[0] else f"{BINS[BINS.index(bound)-1]}-{bound-1}"
    return f">={BINS[-1]}"

def counts(rows, keys):
    return tuple(sum(int(r[k]) for r in rows) for k in keys)

def audit(root, out):
    metrics, sizes, pairs, cases = [], [], [], []
    for run, folder in RUNS.items():
        base = root/folder
        comparison = read_csv(base/"model_comparison.csv")
        test_rows = [r for r in comparison if r["split"]=="test"]
        check(len(test_rows)==len(EXPECTED[run]) and {int(r["latent_dim"]) for r in test_rows}==EXPECTED[run],f"{run}: model coverage")
        by_model = {}
        for directory in sorted((base/"models").iterdir()):
            if not directory.is_dir():
                continue
            preset = json.loads((directory/"best_preset.json").read_text(encoding="utf-8-sig"))
            name = preset["name"]
            matching = [r for r in test_rows if r["model_name"]==name]
            check(len(matching)==1,f"{run}/{name}: missing comparison")
            r=matching[0]; latent=int(r["latent_dim"])
            check(latent not in by_model,f"{run}/{latent}: duplicate")
            per_image = [x for x in read_csv(directory/"test_results.csv") if x["split"]=="test"]
            per_object = [x for x in read_csv(directory/"test_objects.csv") if x["split"]=="test"]
            check(len(per_image)==58 and len({x["image"] for x in per_image})==58,f"{run}/{name}: image count")
            check(all(x["split"]=="test" and x["status"]=="ok" for x in per_image),f"{run}/{name}: invalid case")
            tp,fp,fn=counts(per_image,("object_tp","object_fp","object_fn"))
            check((tp,fp,fn)==tuple(int(r[k]) for k in ("object_tp","object_fp","object_fn")),f"{run}/{name}: aggregate mismatch")
            check(tp+fn==213,f"{run}/{name}: truth count")
            check(Counter(x["outcome"] for x in per_object)==Counter({k:v for k,v in zip(("TP","FP","FN"),(tp,fp,fn)) if v}),f"{run}/{name}: object count")
            sc=scores(tp,fp,fn)
            for k in ("precision","recall","f1"):
                close(r[k],sc[k],f"{run}/{name}: {k}")
            pt,pf,pn=counts(per_image,("pixel_tp","pixel_fp","pixel_fn"))
            dice=ratio(2*pt,2*pt+pf+pn); iou=ratio(pt,pt+pf+pn)
            close(r["dice"],dice,f"{run}/{name}: Dice")
            close(r["iou"],iou,f"{run}/{name}: IoU")
            missed=sum(int(x["truth_outside_roi"]) for x in per_image)
            check(missed==int(r["roi_missed_pixels"]),f"{run}/{name}: ROI count")
            ranking=read_csv(directory/"val_ranking.csv")
            val=[x for x in ranking if x["split"]=="val" and int(x["checked"])==115 and int(x["known"])==115 and int(x["errors"])==0 and int(x["rejected"])==0]
            check(bool(val),f"{run}/{name}: validation missing")
            best=max(val,key=lambda x:float(x["f1"]))
            metrics.append(dict(run=run,latent=latent,val_f1=float(best["f1"]),tp=tp,fp=fp,fn=fn,**sc,dice=dice,iou=iou,fp_per_image=fp/58,roi_missed_pixels=missed,roi_missed_fraction=ratio(missed,pt+pn)))
            groups=defaultdict(Counter)
            truth={}
            for x in per_object:
                if x["outcome"] in ("TP","FN"):
                    key=(x["image"],x["reference"])
                    check(key not in truth,f"{run}/{name}: duplicate reference")
                    truth[key]=(x["outcome"],float(x["area_px"]))
                    groups[area_bin(float(x["area_px"]))][x["outcome"]]+=1
            for band,g in sorted(groups.items()):
                sizes.append(dict(run=run,latent=latent,area_px_band=band,tp=g["TP"],fn=g["FN"],recall=ratio(g["TP"],g["TP"]+g["FN"])))
            by_model[latent]=truth
            for x in per_image:
                cases.append(dict(run=run,latent=latent,image=Path(x["image"].replace(chr(92),"/")).name,tp=x["object_tp"],fp=x["object_fp"],fn=x["object_fn"],roi_missed_pixels=x["truth_outside_roi"],dice=x["dice"],iou=x["iou"]))
        check(set(by_model)==EXPECTED[run],f"{run}: missing model directories")
        if 32 in by_model and 128 in by_model:
            a,b=by_model[32],by_model[128]
            check(set(a)==set(b),f"{run}: reference identity mismatch")
            for k in a:
                check(a[k][1]==b[k][1],f"{run}: reference area mismatch")
            pair=Counter((a[k][0],b[k][0]) for k in a)
            pairs.append(dict(run=run,both_tp=pair["TP","TP"],only_l32=pair["TP","FN"],only_l128=pair["FN","TP"],both_fn=pair["FN","FN"]))
    out.mkdir(parents=True,exist_ok=False)
    for name,rows in (("metrics",metrics),("size_recall",sizes),("paired_truth",pairs),("image_errors",cases)):
        write_csv(out/(name+".csv"),rows)
    lines=["# Offline audit (exploratory TEST only)","", "No training, inference or selection on TEST. Size bands are original image pixels, not percent of ball area. Causes of FP/FN cannot be proven from CSV alone.","","| Run | L | VAL F1 | TEST F1 | F2 | FP | FN | ROI missed fraction |","|---|---:|---:|---:|---:|---:|---:|---:|"]
    for r in sorted(metrics,key=lambda r:(r["run"],r["latent"])):
        lines.append(f'| {r["run"]} | {r["latent"]} | {r["val_f1"]:.4f} | {r["f1"]:.4f} | {r["f2"]:.4f} | {r["fp"]} | {r["fn"]} | {r["roi_missed_fraction"]:.4f} |')
    lines.extend(["","## Paired reference outcomes","","| Run | Both TP | Only L32 | Only L128 | Both FN |","|---|---:|---:|---:|---:|"])
    for r in pairs:
        lines.append(f'| {r["run"]} | {r["both_tp"]} | {r["only_l32"]} | {r["only_l128"]} | {r["both_fn"]} |')
    (out/"report.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(f"PASS: {len(metrics)} model/run combinations, {len(cases)} image records")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    audit(a.root,a.output)
