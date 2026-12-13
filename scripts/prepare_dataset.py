#!/usr/bin/env python3
"""Extract an already frozen dataset variant and validate its data contract.
Never creates or changes a split, and never overwrites an existing dataset.
"""
import argparse, csv, hashlib, zipfile, shutil
from pathlib import Path, PurePosixPath
from collections import Counter

CLASSES = ["paper","plastic","metal","glass","electronics","organic","municipal","other"]
EXPECTED = {"Full":{"train":4155,"val":107,"test":173},"Compact":{"train":863,"val":107,"test":173}}

def sha256(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()
def read_csv(p):
    with p.open(newline="",encoding="utf-8-sig") as f: return list(csv.DictReader(f))

def prepare(folder,variant,output):
    folder,output=Path(folder),Path(output)
    inventory=read_csv(folder/"archive_inventory.csv")
    parts=sorted([r for r in inventory if r["archive"].startswith("Waste_Sorting_"+variant+"_Part_")],key=lambda r:r["archive"])
    if not parts: raise ValueError("No matching archive parts in inventory")
    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f"Destination is not empty: {output}. Choose a fresh directory.")
    output.mkdir(parents=True,exist_ok=True)
    seen=set()
    for r in parts:
        p=folder/r["archive"]
        if p.stat().st_size!=int(r["size_bytes"]) or sha256(p)!=r["sha256"]: raise ValueError(f"Archive hash/size mismatch: {p}")
        with zipfile.ZipFile(p) as z:
            for info in z.infolist():
                n=PurePosixPath(info.filename)
                if n.is_absolute() or ".." in n.parts or "\\" in info.filename: raise ValueError(f"Unsafe archive path {info.filename}")
                if info.is_dir(): continue
                if info.filename in seen: raise ValueError(f"Duplicate path: {info.filename}")
                seen.add(info.filename)
                target=output.joinpath(*n.parts)
                target.parent.mkdir(parents=True,exist_ok=True)
                with z.open(info) as src,target.open("xb") as dst: shutil.copyfileobj(src,dst)
    classes=[x.strip() for x in (output/"classes.txt").read_text(encoding="utf-8").splitlines() if x.strip() and not x.startswith("#")]
    assert classes==CLASSES
    splits=read_csv(output/"splits.csv"); metadata=read_csv(output/"metadata.csv")
    split_by={r["filename"]:(r["label"],r["split"]) for r in splits}
    meta_by={r["filename"]:r["label"] for r in metadata}
    assert len(split_by)==len(splits)==len(metadata)==len(meta_by)
    assert {k:v[0] for k,v in split_by.items()}==meta_by
    assert {p.relative_to(output/"images").as_posix() for p in (output/"images").rglob("*") if p.is_file()}==set(split_by)
    assert all(v[0] in CLASSES and v[1] in ("train","val","test") for v in split_by.values())
    counts=dict(Counter(r["split"] for r in splits))
    assert counts==EXPECTED[variant],(variant,counts)
    master=read_csv(output/"student_splits.csv")
    assert len(master)==741
    assert all(split_by[r["filename"]]==(r["label"],r["split"]) for r in master)
    assert {r["filename"] for r in splits if r["split"]!="train"}=={r["filename"] for r in master if r["split"]!="train"}
    print(f"{variant}: {counts}; {len(splits)} files. Ready for the existing project data loader.")
    print("Data directory:", output.resolve())
    return counts

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--folder",required=True)
    p.add_argument("--variant",choices=["Full","Compact"],required=True)
    p.add_argument("--output",required=True)
    a=p.parse_args()
    prepare(a.folder,a.variant,a.output)
