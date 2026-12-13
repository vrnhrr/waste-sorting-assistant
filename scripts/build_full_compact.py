#!/usr/bin/env python3
"""Build Full and Compact from the immutable student split, curated online manifest and stress ZIP.

Dependencies: Pillow, numpy, scipy.
All student assignments, labels and JPEG bytes are copied verbatim.
Only online rows from the earlier curated manifest are used, not old student rows.
Stress wins over an ONLINE candidate not yet admitted to training; students win over stress.
Perceptual checks are a conservative screen, not proof of distinct physical objects.
"""
import argparse, csv, io, hashlib, json, zipfile, re, sys, shutil
from pathlib import Path, PurePosixPath
from collections import Counter, defaultdict
from PIL import Image, ImageOps
import numpy as np
from scipy.fft import dctn

CLASSES = ["paper","plastic","metal","glass","electronics","organic","municipal","other"]
SPLITS = ["train","val","test"]
LIMIT = 92_000_000  # below 100 MiB connector limit (and 512 MB user limit)
TARGET = 150
META = ["filename","collector","session","device","location","lighting","label"]
def sha(b): return hashlib.sha256(b).hexdigest()
def sha_file(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()
def norm(s): return re.sub(r"[\s_]+","_",PurePosixPath(str(s).replace("\\","/")).name.casefold())
def read_csv(z,n):
    return list(csv.DictReader(io.StringIO(z.read(n).decode("utf-8-sig"))))
def csv_bytes(rows,fields=None):
    if fields is None:
        fields=list(dict.fromkeys(k for r in rows for k in r))
    b=io.StringIO(newline="")
    w=csv.DictWriter(b,fieldnames=fields,extrasaction="ignore",lineterminator="\n")
    w.writeheader(); w.writerows(rows)
    return b.getvalue().encode("utf-8")
def fingerprints(data):
    with Image.open(io.BytesIO(data)) as original:
        im=ImageOps.exif_transpose(original).convert("L")
        ph=dctn(np.asarray(im.resize((32,32),Image.Resampling.LANCZOS),dtype=float),norm="ortho")[:8,:8]
        mask=ph>np.median(ph)
        dh=np.asarray(im.resize((9,8),Image.Resampling.LANCZOS))
        return int.from_bytes(np.packbits(mask.ravel()).tobytes(),"big"),int.from_bytes(np.packbits((dh[:,1:]>dh[:,:-1]).ravel()).tobytes(),"big")
def close(a,b):
    return (a[0]^b[0]).bit_count()<=7 and (a[1]^b[1]).bit_count()<=8
def source_keys(r):
    return {r.get(k,"") for k in ("source_sha256","approved_jpeg_sha256","sha256_source","sha256_output","source_copy_sha256","stress_jpeg_sha256") if r.get(k,"") and r[k] not in ("Unknown","unknown")}
def verify_images(z, rows, key, path_fn, sha_key):
    out=[]
    for r in rows:
        p=path_fn(r); b=z.read(p)
        d=sha(b)
        if r.get(sha_key) and r[sha_key]!=d:
            raise ValueError(f"Hash mismatch: {p}")
        out.append((r[key],d,fingerprints(b)))
    return out
def make_parts(out, stem, files, docs, zippers):
    """Independently extractable archives, all paths relative to a single data root.
    Only part 01 contains shared documentation. Archive compression is STORED for already
    compressed JPEGs. Use an upper-bound estimate and verify exact final byte sizes.
    """
    parts=[]; chunk=[]; size=sum(len(v)+500 for v in docs.values())+10000
    for dest,zipkey,src,n in files:
        if chunk and size+n+400>LIMIT:
            parts.append(chunk); chunk=[]; size=10000
        chunk.append((dest,zipkey,src,n)); size+=n+400
    if chunk or not parts: parts.append(chunk)
    inventory=[]
    for i,chunk in enumerate(parts,1):
        p=out/f"{stem}_Part_{i:02d}.zip"
        with zipfile.ZipFile(p,"w",compression=zipfile.ZIP_STORED) as w:
            if i==1:
                for name,content in docs.items(): w.writestr(name,content,compress_type=zipfile.ZIP_DEFLATED)
            for dest,zipkey,src,n in chunk:
                data=zippers[zipkey].read(src)
                assert len(data)==n, src
                w.writestr(dest,data)
        assert p.stat().st_size < 104_857_600
        inventory.append({"archive":p.name,"size_bytes":p.stat().st_size,"images":len(chunk),"classes":";".join(sorted({d[0].split("/")[1] for d in chunk})),"docs":i==1,"sha256":sha_file(p)})
    return inventory
def verify_parts(out,inventory,expected,expected_splits,expected_metadata):
    found={}
    for part in inventory:
        p=out/part["archive"]
        with zipfile.ZipFile(p) as z:
            assert z.testzip() is None
            for n in z.namelist():
                if n.startswith("images/"):
                    if n in found: raise ValueError(f"Duplicate path {n}")
                    found[n]=sha(z.read(n))
            if part["docs"]:
                assert {r["filename"]:(r["label"],r["split"]) for r in read_csv(z,"splits.csv")}==expected_splits
                assert {r["filename"]:r["label"] for r in read_csv(z,"metadata.csv")}==expected_metadata
    assert found==expected, "Inventory mismatch"
def main(args):
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(args.student) as sz, zipfile.ZipFile(args.online) as oz, zipfile.ZipFile(args.stress) as tz:
        print("Reading manifests and fixed student split...",flush=True)
        meta=read_csv(sz,"metadata.csv")
        master=read_csv(sz,"student_splits.csv")
        students_all=read_csv(sz,"manifest.csv")
        approved=[r for r in students_all if r["included_in_main_dataset"].casefold()=="yes"]
        ass={r["filename"]:r for r in master}
        student_by_path={r["final_relative_path"][7:]:r for r in approved}
        assert set(ass)==set(student_by_path)=={r["filename"] for r in meta}
        assert len(master)==741 and Counter(r["split"] for r in master)=={"train":461,"val":107,"test":173}
        for r in master:
            assert r["label"] in CLASSES and r["label"]==student_by_path[r["filename"]]["final_category"]
        for k in ("group_id","split_component","split_session"):
            gp=defaultdict(set)
            for r in master: gp[r[k]].add(r["split"])
            assert all(len(v)==1 for v in gp.values()),k
        online=[r for r in read_csv(oz,"manifest.csv") if r["source"]=="realwaste_online"]
        stress=read_csv(tz,"stress_metadata.csv")
        assert len({r["filename"] for r in stress})==len(stress)
        print(f"Student {len(master)}; online curated candidates {len(online)}; stress {len(stress)}",flush=True)
        # Compare exact hashes, known groups and visual fingerprints before admitting online rows.
        student_hash=set().union(*(source_keys(r) for r in approved))
        student_names={norm(r[k]) for r in approved for k in ("original_filename","final_filename","source_file_basename") if r.get(k)}
        student_groups={r["group_id"] for r in approved}
        stress_excl=[]
        student_fp=verify_images(sz,master,"filename",lambda r:"images/"+r["filename"],"approved_jpeg_sha256")
        stress_fp=verify_images(tz,stress,"filename",lambda r:r["filename"],"stress_jpeg_sha256")
        stress_kept=[]
        for r,(_,digest,fp) in zip(stress,stress_fp):
            reason=None
            if source_keys(r)&student_hash or norm(r["original_filename"]) in student_names: reason="student_exact_source_or_name"
            elif r.get("related_group") in student_groups: reason="student_documented_group"
            else:
                hit=next((x for x in student_fp if close(fp,x[2])),None)
                if hit: reason="student_conservative_visual_match:"+hit[0]
            if reason:
                stress_excl.append({"filename":r["filename"],"original_filename":r["original_filename"],"reason":reason})
            else: stress_kept.append(r)
        keepnames={r["filename"] for r in stress_kept}
        stress_fp=[x for x in stress_fp if x[0] in keepnames]
        stress_hash=set().union(*(source_keys(r) for r in stress_kept)) if stress_kept else set()
        rw_reserved={norm(r["original_filename"]):r["filename"] for r in stress_kept if "realwaste" in (r["contributor"]+" "+r["previous_source_status"]).casefold()}
        online_kept=[]; excluded=[]; seen=set(); online_fps={}
        for i,r in enumerate(sorted(online,key=lambda r:r["filename"])):
            reason=""; label=r["label"]; p="images/"+r["filename"]
            if label not in CLASSES: reason="unsupported_label"
            elif norm(r["original_name"]) in rw_reserved:
                reason="reserved_stress_source:"+rw_reserved[norm(r["original_name"])]
            elif source_keys(r)&stress_hash: reason="reserved_stress_hash"
            elif source_keys(r)&student_hash: reason="student_source_hash"
            elif r["filename"] in ass: reason="student_filename"
            if not reason:
                b=oz.read(p); digest=sha(b)
                if digest!=r["sha256_output"]: raise ValueError("Online manifest hash mismatch "+p)
                if digest in seen: reason="duplicate_online_exact"
                else:
                    fp=fingerprints(b)
                    hit=next((x for x in stress_fp if close(fp,x[2])),None)
                    if hit: reason="reserved_stress_visual_match:"+hit[0]
                    else:
                        hit=next((x for x in student_fp if close(fp,x[2])),None)
                        if hit: reason="student_conservative_visual_match:"+hit[0]
            if reason: excluded.append({"filename":r["filename"],"original_filename":r["original_name"],"label":label,"source":r["archive"],"reason":reason})
            else:
                online_kept.append(r); seen.add(digest); online_fps[r["filename"]]=fp
            if (i+1)%500==0: print(f"Checked {i+1}/{len(online)} online; accepted {len(online_kept)}",flush=True)
        # Compact selection: diversify across original RealWaste categories first, then greedy
        # farthest point sampling in fingerprint space. Stable ordering breaks all ties.
        nstudent=Counter(r["label"] for r in master)
        nstudent_train=Counter(r["label"] for r in master if r["split"]=="train")
        compact=[]
        for c in CLASSES:
            candidates=sorted([r for r in online_kept if r["label"]==c],key=lambda r:(r["source_label"],r["filename"]))
            need=max(0,TARGET-nstudent[c])
            if need>=len(candidates): compact.extend(candidates);continue
            if not need: continue
            # At least one representative of each upstream material bucket when possible.
            groups=defaultdict(list)
            for r in candidates: groups[r["source_label"]].append(r)
            selected=[]; used=set()
            for group in sorted(groups):
                if len(selected)>=need: break
                r=groups[group][len(groups[group])//2];selected.append(r);used.add(r["filename"])
            while len(selected)<need:
                prev=online_fps[selected[-1]["filename"]]
                if len(selected)==len(used) and len(selected)==min(len(groups),need):
                    min_d={r["filename"]:min((online_fps[r["filename"]][0]^online_fps[s["filename"]][0]).bit_count()+(online_fps[r["filename"]][1]^online_fps[s["filename"]][1]).bit_count() for s in selected) for r in candidates if r["filename"] not in used}
                else:
                    for fn in min_d:
                        f=online_fps[fn]; min_d[fn]=min(min_d[fn],(f[0]^prev[0]).bit_count()+(f[1]^prev[1]).bit_count())
                fn=max(min_d,key=lambda k:(min_d[k],k)); r=next(r for r in candidates if r["filename"]==fn)
                selected.append(r);used.add(fn);del min_d[fn]
            compact.extend(selected)
        assert {r["filename"] for r in compact}<={r["filename"] for r in online_kept}
        # Preserve the student audit in each dataset; distinguish its scope from merged inventories.
        inherited_names=["classes.txt","collection_contributions.csv","duplicate_groups.csv","label_review_50.csv","label_corrections.csv","student_splits.csv","split_sessions.csv","split_by_collector.csv","split_group_audit.csv","metadata_recovery.csv","README_SPLIT.md","split_plan.json","build_student_split.py"]
        inherited={n:sz.read(n) for n in inherited_names}
        # Keep the 951-row student manifest and prior exclusions as a separate audit trail.
        inherited["audit/student_manifest_all_records.csv"]=sz.read("manifest.csv")
        inherited["audit/student_excluded.csv"]=sz.read("excluded.csv")
        inherited["audit/student_sources.csv"]=sz.read("sources.csv")
        inherited["audit/student_class_counts.csv"]=sz.read("class_counts.csv")
        inherited["audit/student_class_counts_per_split.csv"]=sz.read("class_counts_per_split.csv")
        inherited["audit/online_prior_exclusions.csv"]=oz.read("excluded.csv")
        inherited["audit/stress_screen.csv"]=csv_bytes(stress_excl,["filename","original_filename","reason"])
        inherited["audit/online_pool_screen.csv"]=csv_bytes(excluded,["filename","original_filename","label","source","reason"])
        base_sources=sz.read("SOURCES.md").decode()
        online_sources=oz.read("SOURCES.md").decode()
        stress_note=f"Stress: {len(stress_kept)}/{len(stress)} supplied photos retained; {len(stress_excl)} dropped for overlap with student originals. Existing pre-freeze photos are supplementary stress evidence, not the written brief's 50-new-post-freeze collection. {len(excluded)} curated online candidates excluded at merging, including stress reservations."
        combined={}
        comparison=[]
        all_inventories=[]
        for name,chosen in (("Full",online_kept),("Compact",compact)):
            print("Packaging",name,len(chosen),flush=True)
            selected=sorted(chosen,key=lambda r:(CLASSES.index(r["label"]),r["filename"]))
            splits=[{"filename":r["filename"],"label":r["label"],"split":r["split"]} for r in master]
            metas=[dict(r) for r in meta]
            manifests=[]
            for r in approved:
                copy=dict(r);copy["filename"]=r["final_relative_path"][7:];copy["label"]=r["final_category"];copy["source_url"]="";copy["license"]="Private authorized coursework only";manifests.append(copy)
            for j,r in enumerate(selected):
                fn=r["filename"];label=r["label"];splits.append({"filename":fn,"label":label,"split":"train"})
                metas.append({"filename":fn,"collector":r["collector"],"session":"Unknown","device":r["device"] or "Unknown","location":r["location"] or "Unknown","lighting":r["lighting"] or "Unknown","label":label})
                manifests.append({"image_id":"RW:"+r["original_name"],"original_filename":r["original_name"],"final_filename":PurePosixPath(fn).name,"filename":fn,"label":label,"original_category":r["source_label"],"final_category":label,"label_changed":"Yes" if r["source_label"].casefold()!=label else "No","decision_status":"approved_online_prior_mapping","correction_reason":r["reason"],"collector":r["collector"],"source_type":"realwaste_online","source_archive":r["archive"],"capture_date":r["capture_date"] or "Unknown","device":r["device"] or "Unknown","location":r["location"] or "Unknown","lighting":r["lighting"] or "Unknown","session":"Unknown","group_id":"","review_method":"prior_AI_assisted_mapping","human_review_status":"not_independently_confirmed","included_in_main_dataset":"Yes","final_relative_path":"images/"+fn,"source_entry":r["entry"],"source_file_basename":r["original_name"],"source_sha256":r["sha256_source"],"approved_jpeg_sha256":r["sha256_output"],"split":"train","source_url":r["source_url"],"license":r["license"]})
            counts=Counter((r["label"],r["split"]) for r in splits)
            nc=Counter(r["label"] for r in chosen)
            classes=[]
            for c in CLASSES:
                total=sum(counts[c,s] for s in SPLITS)
                classes.append({"category":c,"student":nstudent[c],"online_train":nc[c],"train":counts[c,"train"],"val":counts[c,"val"],"test":counts[c,"test"],"total":total,"shortage_to_150":max(0,150-total),"shortage_to_200":max(0,200-total)})
            combined[name]=classes
            rows_source=read_csv(sz,"sources.csv")
            for archive,rs in sorted(((a,[r for r in chosen if r["archive"]==a]) for a in set(r["archive"] for r in chosen))):
                rows_source.append({"source_archive":archive,"source_type":"realwaste_online","collection_location":"RealWaste landfill imagery; source labels mapped in previous curated pool","archive_bytes":"","records":len(rs),"approved":len(rs),"access":"Private noncommercial coursework; retain attribution; verify conflicting upstream license terms before redistribution","source_url":"https://doi.org/10.24432/C5SS4G"})
            current_excl=excluded+([{"filename":r["filename"],"original_filename":r["original_name"],"label":r["label"],"source":r["archive"],"reason":"eligible_full_only_not_selected_for_compact"} for r in online_kept if r["filename"] not in {x["filename"] for x in compact}] if name=="Compact" else [])
            d=dict(inherited)
            d.update({"metadata.csv":csv_bytes(metas,META),"manifest.csv":csv_bytes(manifests),"splits.csv":csv_bytes(splits,["filename","label","split"]),"class_counts.csv":csv_bytes(classes),"class_counts_per_split.csv":csv_bytes(classes),"sources.csv":csv_bytes(rows_source),"excluded.csv":csv_bytes(current_excl,["filename","original_filename","label","source","reason"]),"SOURCES.md":(base_sources+"\n\n## Supplementary curated online pool\n"+online_sources).encode(),"README.md":(f"# Waste Sorting {name}\n\nExtract all numbered parts into ONE data directory. Part 01 carries documentation. Use images/, classes.txt, metadata.csv and splits.csv. Do not randomly split images. Student labels/bytes and splits are immutable. Online data enters training only. Full uses the previously curated, documented eligible RealWaste pool; Compact selects a deterministic diverse subset to reach 150 total/class where possible. No approved student photograph is removed.\n\nStudent splits: 461 train, 107 val, 173 test. Added {len(chosen)} online training images. All eight categories preserved; read class_counts.csv for actual shortages. {stress_note}\n\nThe original written brief specifies original team photos and no downloaded main images; use these supplementary versions only under the instructor's permission as reported by the student. The previous online pool uses source material labels and AI-assisted selection, not exhaustive independent Vilnius-disposal verification. Domain shift and class ambiguity remain. Never tune on test. Report per-class support and macro-F1; use training-only weights/augmentation. Some evaluation classes have extremely small supports. Keep photos and contributor metadata private. The inherited audit files describe the student dataset, not new independent human reviews.\n").encode()})
            d["dataset_quality_report.md"]=(f"# {name} quality report\n\n- Student inventory: 741 identical approved photographs; 461 train / 107 val / 173 test.\n- Online: {len(chosen)}, train only; source-labeled and previously curated, not newly re-annotated.\n- Student train imbalance range 13–125 before supplementation. Compute class weights from training counts only; same rule for both datasets. Use only validation to select model/dataset.\n- Class shortages are in class_counts.csv; never fabricate or force a label.\n- {stress_note}\n- Exact source/output hash, normalized reserved-source filename and conservative perceptual checks (pHash distance <=7 AND dHash <=8). No guarantee of all related physical items across sources.\n- Main comparison changes online quantity and composition; Full vs Compact also changes class distribution and number of updates per epoch. Disclose schedule, seeds, training times and domain shift.\n- Capture/session provenance and contributor records preserved. Unknown is not invented.\n").encode()
            files=[]; expected={}
            for r in master:
                p="images/"+r["filename"]; files.append((p,"student",p,sz.getinfo(p).file_size));expected[p]=r["approved_jpeg_sha256"]
            for r in selected:
                p="images/"+r["filename"];files.append((p,"online",p,oz.getinfo(p).file_size));expected[p]=r["sha256_output"]
            files.sort(key=lambda t:(CLASSES.index(t[0].split("/")[1]),t[0]))
            inv=make_parts(out,"Waste_Sorting_"+name,files,d,{"student":sz,"online":oz})
            verify_parts(out,inv,expected,{r["filename"]:(r["label"],r["split"]) for r in splits},{r["filename"]:r["label"] for r in metas})
            all_inventories.extend(inv)
            comparison.append((name,expected,{r["filename"]:(r["label"],r["split"]) for r in splits}))
        _,full_inv,full_split=comparison[0]; _,compact_inv,compact_split=comparison[1]
        assert all(full_inv[p]==h for p,h in compact_inv.items())
        assert {p:x for p,x in full_split.items() if x[1]!="train"}=={p:x for p,x in compact_split.items() if x[1]!="train"}
        # Also uploadable parts of the student archive, with full original documentation.
        sd={n:sz.read(n) for n in sz.namelist() if not n.startswith("images/") and not n.endswith("/")}
        sf=[("images/"+r["filename"],"student","images/"+r["filename"],sz.getinfo("images/"+r["filename"]).file_size) for r in master]
        sf.sort(key=lambda t:(CLASSES.index(t[0].split("/")[1]),t[0]))
        si=make_parts(out,"Student_Dataset_Split",sf,sd,{"student":sz})
        verify_parts(out,si,{"images/"+r["filename"]:r["approved_jpeg_sha256"] for r in master},{r["filename"]:(r["label"],r["split"]) for r in master},{r["filename"]:r["label"] for r in meta})
        all_inventories.extend(si)
        # If any stress entries overlap a student image, issue a corrected archive, never alter original.
        if stress_excl:
            with zipfile.ZipFile(out/"Stress_Dataset_Checked.zip","w",zipfile.ZIP_DEFLATED) as w:
                for r in stress_kept:w.writestr(r["filename"],tz.read(r["filename"]))
                w.writestr("stress_metadata.csv",csv_bytes(stress_kept))
                w.writestr("stress_excluded.csv",csv_bytes(stress_excl))
                w.writestr("stress_counts.csv",csv_bytes([{"category":c,"count":sum(r["final_category"].casefold()==c for r in stress_kept)} for c in CLASSES]))
                w.writestr("README.md",stress_note)
        comp_rows=[]
        for f,c in zip(combined["Full"],combined["Compact"]):
            comp_rows.append({"category":f["category"],"student":f["student"],"full_online":f["online_train"],"compact_online":c["online_train"],"full_train":f["train"],"compact_train":c["train"],"val":f["val"],"test":f["test"],"full_total":f["total"],"compact_total":c["total"],"full_shortage_150":f["shortage_to_150"],"compact_shortage_150":c["shortage_to_150"],"full_shortage_200":f["shortage_to_200"],"compact_shortage_200":c["shortage_to_200"]})
        (out/"dataset_comparison.csv").write_bytes(csv_bytes(comp_rows))
        (out/"archive_inventory.csv").write_bytes(csv_bytes(all_inventories))
        (out/"online_exclusions_at_merge.csv").write_bytes(csv_bytes(excluded,["filename","original_filename","label","source","reason"]))
        (out/"stress_overlap_check.csv").write_bytes(csv_bytes(stress_excl,["filename","original_filename","reason"]))
        summary={"student":len(master),"student_split":dict(Counter(r["split"] for r in master)),"online_candidates":len(online),"online_excluded":len(excluded),"online_exclusion_reasons":dict(Counter(r["reason"].split(":")[0] for r in excluded)),"full_online":len(online_kept),"compact_online":len(compact),"stress_input":len(stress),"stress_retained":len(stress_kept),"stress_exclusions":stress_excl,"full_total":len(full_inv),"compact_total":len(compact_inv),"classes":comp_rows,"archives":all_inventories}
        (out/"build_summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
        print(json.dumps({k:v for k,v in summary.items() if k not in ("classes","archives")},indent=2),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--student",required=True);p.add_argument("--online",required=True);p.add_argument("--stress",required=True);p.add_argument("--out",required=True)
    main(p.parse_args())
