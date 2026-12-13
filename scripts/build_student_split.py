#!/usr/bin/env python3
"""Reproduce the frozen student-image split (no random image-level assignment).

Usage:
  python build_student_split.py --input Student_Dataset_Final.zip \
    --plan split_plan.json --recovery metadata_recovery.csv \
    --output Student_Dataset_Split.zip --report-dir split_outputs

Standard-library implementation. The metadata recovery CSV is a documented input
from the original-file EXIF recovery pass; the original photos are not needed
to reproduce the split. No model predictions or training results are used.
"""
from pathlib import Path
import argparse, csv, io, json, hashlib, zipfile
from collections import Counter, defaultdict

SPLITS = ("train", "val", "test")

def read_csv(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline="")))

def to_csv(rows, fields=None):
    if fields is None:
        fields = list(rows[0]) if rows else []
    s = io.StringIO(newline="")
    writer = csv.DictWriter(s, fieldnames=fields, extrasaction="raise", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return s.getvalue().encode("utf-8")

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def require(condition, message):
    if not condition:
        raise ValueError(message)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--recovery", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report-dir", type=Path, default=Path("split_outputs"))
    args = parser.parse_args()
    require(args.input.resolve() != args.output.resolve(), "Use a new ZIP; do not overwrite the input.")
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    require(sha256_file(args.input) == plan["input_archive_sha256"], "Input archive fingerprint does not match the reviewed dataset.")
    recovery_rows = read_csv(args.recovery.read_bytes())
    recovery = {r["image_id"]: r for r in recovery_rows}
    require(len(recovery) == len(recovery_rows), "Repeated recovery record")
    args.report_dir.mkdir(parents=True, exist_ok=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.input) as src:
        classes = src.read("classes.txt").decode("utf-8-sig").split()
        require(classes == plan["class_order"], "Class order changed")
        manifest = read_csv(src.read("manifest.csv"))
        approved = [r for r in manifest if r["included_in_main_dataset"] == "Yes"]
        md = read_csv(src.read("metadata.csv"))
        documented_groups = read_csv(src.read("duplicate_groups.csv"))
        groups_by_id = {r["image_id"]: r["group_id"] for r in documented_groups}
        metadata = {r["filename"]: r for r in md}
        require(len(approved) == len(md) == plan["expected_approved_images"], "Wrong image count")
        require(len(metadata) == len(md), "Duplicate metadata filename")
        require(len({r["image_id"] for r in manifest}) == len(manifest), "Duplicate manifest ID")
        require(len({r["group_id"] for r in approved}) == plan["expected_distinct_documented_groups"], "Documented group count changed")
        require(all(r["group_id"] and groups_by_id.get(r["image_id"]) == r["group_id"] for r in approved), "Group register mismatch")
        inventory = {n for n in src.namelist() if n.startswith("images/") and n.lower().endswith(".jpg")}
        expected = {r["final_relative_path"] for r in approved}
        require(len(expected) == len(approved) and inventory == expected, "Image paths do not match approved manifest")
        require({n.removeprefix("images/") for n in inventory} == set(metadata), "Metadata paths do not match images")
        hashes = set()
        for r in approved:
            name = r["final_relative_path"]
            path = name.removeprefix("images/")
            require(name == "images/" + path and path.split("/")[0] == r["final_category"] == metadata[path]["label"], "Class/path mismatch: "+path)
            h = hashlib.sha256(src.read(name)).hexdigest()
            require(h == r["approved_jpeg_sha256"], "Image bytes changed: "+name)
            require(h not in hashes, "Exact duplicate: "+name)
            hashes.add(h)
            # Original source EXIF recovery is separate and documented.
            rec = recovery.get(r["image_id"])
            if rec and rec["recovered_capture_date"]:
                require(rec["original_filename"] == r["original_filename"] and rec["collector"] == r["collector"], "Recovery record identity mismatch")
                r["capture_date"] = rec["recovered_capture_date"]
                r["capture_date_basis"] = "Recovered from original capture EXIF; unique original filename in supplied archive"
                r["session"] = r["collector"] + "_" + r["capture_date"]
                r["session_basis"] = "Inferred collector and recovered EXIF calendar date (conservative date bucket)"
                if rec["recovered_device"]:
                    r["device"] = rec["recovered_device"]
                    r["device_basis"] = "Recovered from original capture EXIF"
                metadata[path]["device"] = r["device"]
                metadata[path]["session"] = r["session"]
            if r["collector"] in plan["collector_wide_blocks"]:
                session = r["collector"] + "_COLLECTOR_BLOCK"
                basis = "Collector-wide conservative block: some or all session dates missing"
            elif r["image_id"] in plan["unverified_session_overrides"]:
                override = plan["unverified_session_overrides"][r["image_id"]]
                session = override["split_session"]
                basis = override["basis"]
                require(r["capture_date"] == "Unknown", "Inferred session is not an EXIF capture date")
            else:
                session = r["session"]
                basis = r["session_basis"]
                require(session and session != "Unknown", "Unresolved session needs conservative assignment")
            r["split_session"] = session
            r["split_session_basis"] = basis

        # Union whole sessions / collector blocks when any documented object or
        # scene group crosses them. Lexicographic roots make IDs deterministic.
        parent = {r["split_session"]: r["split_session"] for r in approved}
        def root(s):
            while s != parent[s]:
                parent[s] = parent[parent[s]]
                s = parent[s]
            return s
        def union(a, b):
            a, b = root(a), root(b)
            if a != b:
                parent[max(a,b)] = min(a,b)
        by_group = defaultdict(set)
        for r in approved:
            by_group[r["group_id"]].add(r["split_session"])
        for sessions in by_group.values():
            sessions = sorted(sessions)
            for s in sessions[1:]:
                union(sessions[0], s)
        assignments = plan["component_assignments"]
        require({root(s) for s in parent} == set(assignments), "Connected components changed; do not silently reassign.")
        for r in approved:
            r["split_component"] = root(r["split_session"])
            r["split"] = assignments[r["split_component"]]
            require(r["split"] in SPLITS, "Invalid split")
        for r in manifest:
            if r["included_in_main_dataset"] != "Yes":
                for field in ("split_session", "split_session_basis", "split_component", "split"):
                    r[field] = ""
        for key in ("group_id", "split_session", "split_component"):
            buckets = defaultdict(set)
            for r in approved:
                buckets[r[key]].add(r["split"])
            require(all(len(v)==1 for v in buckets.values()), "Cross-split leakage in "+key)
        totals = Counter(r["split"] for r in approved)
        require(dict(totals) == plan["expected_counts"], "Split counts changed")
        by_class = Counter((r["final_category"],r["split"]) for r in approved)
        group_by_class = defaultdict(set)
        for r in approved:
            group_by_class[(r["final_category"],r["split"])].add(r["group_id"])
        require(all(by_class[c,s]>0 for c in classes for s in SPLITS), "A class is missing from a split")
        rank = {c:i for i,c in enumerate(classes)}
        ordered = sorted(approved,key=lambda r:(rank[r["final_category"]],r["final_relative_path"]))
        basic = [{"filename":r["final_relative_path"].removeprefix("images/"),"label":r["final_category"],"split":r["split"]} for r in ordered]
        master = [{**b, "image_id":r["image_id"],"collector":r["collector"],"original_filename":r["original_filename"],
                   "group_id":r["group_id"],"session":r["session"],"split_session":r["split_session"],
                   "split_session_basis":r["split_session_basis"],"split_component":r["split_component"],
                   "approved_jpeg_sha256":r["approved_jpeg_sha256"]} for b,r in zip(basic,ordered)]
        count_rows = []
        for c in classes:
            rec = {"category":c,**{s:by_class[c,s] for s in SPLITS}}
            rec["total"] = sum(rec[s] for s in SPLITS)
            for s in SPLITS:
                rec[s+"_documented_groups"] = len(group_by_class[c,s])
            rec["shortage_to_150"] = max(0,150-rec["total"])
            rec["shortage_to_200"] = max(0,200-rec["total"])
            count_rows.append(rec)
        collectors = sorted({r["collector"] for r in approved})
        by_coll = Counter((r["collector"],r["split"]) for r in approved)
        coll_rows = [{"collector":c,**{s:by_coll[c,s] for s in SPLITS},"total":sum(by_coll[c,s] for s in SPLITS)} for c in collectors]
        units = defaultdict(list)
        for r in approved:
            units[r["split_session"]].append(r)
        session_rows = [{"split_session":k,"split_component":v[0]["split_component"],"split":v[0]["split"],
                         "collectors":";".join(sorted({r["collector"] for r in v})),
                         "images":len(v),"documented_groups":len({r["group_id"] for r in v}),
                         **{c:sum(r["final_category"]==c for r in v) for c in classes}}
                        for k,v in sorted(units.items())]
        by_obj = defaultdict(list)
        for r in approved:
            by_obj[r["group_id"]].append(r)
        group_rows = [{"group_id":k,"split":v[0]["split"],"split_component":v[0]["split_component"],
                       "images":len(v),"collectors":";".join(sorted({r["collector"] for r in v})),
                       "sessions":";".join(sorted({r["split_session"] for r in v})),
                       "categories":";".join(sorted({r["final_category"] for r in v}))} for k,v in sorted(by_obj.items())]
        # Check that every legacy audit field is still present.
        fields = list(manifest[0])
        for r in manifest:
            require(set(r)==set(fields),"Manifest fields are inconsistent")
        report = [
            "# Student split — reproducibility and leakage-control report",
            "", "Input: `Student_Dataset_Final.zip` (SHA-256 `"+plan["input_archive_sha256"]+"`).",
            "The original archive is unchanged. This derived archive contains the same 741 approved JPEGs, identical labels and image bytes.",
            "", "## Method", "", plan["method"],
            "A collector/date bucket is used for recorded or recovered EXIF dates, with full-collector fallback when necessary. Three undated images are conservatively grouped using the private split plan; their capture dates stay Unknown.",
            "Whole session blocks were merged wherever documented physical-item/scene groups crossed boundaries. The largest connected block has 453 images and is kept intact. The exact assignments are documented in the restricted split plan and session register.",
            "Actual records: 240 distinct documented group IDs among approved images, 276 across the entire manifest. The earlier README's 211-group count was inconsistent with the register; 211 is the number of unique reviewed images. Groups include singletons and are not proof of 240 physically independent items.",
            "The metadata recovery audit records 180 recovered capture dates/devices from an original contributor archive; 186 approved images still lack recorded capture dates. No missing field was invented.",
            "", "## Counts",
            "", "| Category | Train | Validation | Test | Total |",
            "|---|---:|---:|---:|---:|"
        ]
        for r in count_rows:
            report.append("| {category} | {train} | {val} | {test} | {total} |".format(**r))
        report.append("| **Total** | **{}** | **{}** | **{}** | **{}** |".format(totals["train"],totals["val"],totals["test"],len(approved)))
        report += [
            "", "## Verification", "",
            "- All 741 approved image paths, labels and SHA-256 fingerprints match; no repeated exact SHA-256 in this approved set.",
            "- Every documented group, effective session and connected component occurs in exactly one split.",
            "- All eight classes occur in all three splits. No model results were used to select these partitions.",
            "- Original preparation performed a separate visual-fingerprint screen (pHash <= 7 AND dHash <= 8 across blocks); no candidate pairs met both thresholds. This is a conservative heuristic, not proof that all physical relationships were found.",
            "", "## Limitations and evaluation discipline", "",
            plan["written_requirement_caveat"],
            "Validation contains only 2 Glass, 5 Electronics, 3 Municipal and 4 Other photos, and the test set only 3 Municipal photos. Small and correlated groups make per-class metrics unstable. Report actual support and class-level metrics; avoid claiming robust population performance. Document that collection sessions are inferred date buckets or conservative collector blocks.",
            "Class imbalance is substantial: student training counts range from 13 Municipal to 125 Plastic. Compute class weights or sampling probabilities from TRAIN only, and use augmentation only on TRAIN. Use the same rule across Full and Compact, document it, and select configurations by validation macro-F1. Validation and test must remain unchanged; never use test for model selection.",
            "All future online images enter train only. Reject any online image or stress candidate that overlaps a student image or its related group, rather than moving the student split. If further actual student-group leakage is identified, revise the split BEFORE training; once frozen, do not change it in response to results.",
            "Official requirement: the written brief calls for 150 original team photographs per class (no downloaded images in main dataset) and 50 new stress photos collected after freeze. Any instructor permission to use shared/online data or existing stress candidates should be recorded separately; adding online photos does not change original-photo counts.",
            "", "## Reproduction", "",
            "Run `python build_student_split.py --input Student_Dataset_Final.zip --plan split_plan.json --recovery metadata_recovery.csv --output Student_Dataset_Split.zip --report-dir split_outputs`.",
            "The split is deterministic, so no RNG seed is used. Use fixed seeds for the model experiments as required by the course.",
            "The simple `splits.csv` has exactly `filename,label,split` with filenames relative to `images/`. `student_splits.csv` is the permanent rich master assignment. `class_counts_per_split.csv`, `split_by_collector.csv`, `split_sessions.csv` and `split_group_audit.csv` provide audit evidence.",
            "Keep this dataset and its detailed contributor records private. Share only with authorized course participants. Do not publish photographs or detailed per-image personal information to a public repository.",
            ""
        ]
        report_text="\n".join(report)
        replacements = {
            "metadata.csv":to_csv(md),
            "manifest.csv":to_csv(manifest,fields),
            "README.md":src.read("README.md")+b"\n\n## Derived split version\n\nThis version adds a fixed, audited split and recovers original capture metadata for 180 original photos. See README_SPLIT.md for current counts, grouping limitations and the corrected group count. The original source archive is unchanged.\n",
            "SOURCES.md":src.read("SOURCES.md")+b"\n\nMetadata recovery: supplied original contributor capture archive, exact original filename mapping; source hashes and recovery basis are in metadata_recovery.csv. Other undated originals were rechecked by recorded source SHA-256.\n",
            "splits.csv":to_csv(basic),
            "student_splits.csv":to_csv(master),
            "class_counts_per_split.csv":to_csv(count_rows),
            "split_by_collector.csv":to_csv(coll_rows),
            "split_sessions.csv":to_csv(session_rows),
            "split_group_audit.csv":to_csv(group_rows),
            "metadata_recovery.csv":args.recovery.read_bytes(),
            "split_plan.json":args.plan.read_bytes(),
            "README_SPLIT.md":report_text.encode("utf-8"),
            "build_student_split.py":Path(__file__).read_bytes(),
        }
        for k,v in replacements.items():
            (args.report_dir/k).write_bytes(v)
        with zipfile.ZipFile(args.output,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=5) as dest:
            for name in src.namelist():
                if name in replacements:
                    continue
                dest.writestr(name,src.read(name),compress_type=zipfile.ZIP_STORED if name.lower().endswith(".jpg") else zipfile.ZIP_DEFLATED)
            for name,data in replacements.items():
                dest.writestr(name,data)
    with zipfile.ZipFile(args.output) as check:
        require(check.testzip() is None,"ZIP CRC failure")
        require(len(read_csv(check.read("splits.csv")))==plan["expected_approved_images"],"Incorrect final CSV")
        for row in basic:
            require("images/"+row["filename"] in check.namelist(),"Missing image in output")
    print("Verified:",dict(totals),"all eight classes per split.")
    print("Output:",args.output.resolve(),"bytes:",args.output.stat().st_size)
    print("Reports:",args.report_dir.resolve())

if __name__=="__main__":
    main()
