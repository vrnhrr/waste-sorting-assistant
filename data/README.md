# Data (owner: Anika)

## Dataset contract

- `images/`: approved main dataset photographs, available only to authorized users; no faces, people or personal information visible.
- `stress/`: separate stress photographs (at least 50 new photos collected after main dataset freeze).
- `classes.txt`: class names, one per line, in fixed model output order.
- `metadata.csv`: one record per main image with the required columns `filename,collector,session,device,location,lighting,label`.
- `splits.csv`: one record per main image with `filename,label,split`, where split is exactly `train`, `val` or `test`.
- `src/data_utils.py` reads each split's filename relative to `data/images/`, and maps the label to its index in `classes.txt`. A filename may include a relative category subfolder, but it must match the real image path. Use forward slashes and lowercase class labels.
- Keep additional provenance, original-to-new filename mapping, review history and related-object/session grouping in separate registers or compatible extra columns. Do not expose private paths, precise GPS or unapproved third-party photographs in Git.

## Naming and sources

Original student photos: `TeamName_StudentName_Category_Number.jpg`, e.g. `Team A_Anika_Plastic_001.jpg`. Preserve attribution and original filename in the manifest. Supplementary online photos: `Web_Category_Number.jpg`, e.g. `Web_Glass_001.jpg`. Record source URL, license/usage conditions, retrieval date and publisher when known. Never attribute online images to student collectors. Numbering gaps are fine; each relative filename must identify one file unambiguously. Correct labels and rename only in the private team working copy, not the original shared class folder.

Approved main classes: paper, plastic, metal, glass, electronics, organic, municipal, other (reject). Keep unresolved, unsuitable and ambiguous mixed photos outside the main dataset. Maintain separate original/student-shared/online provenance. The minimum target for the seven waste categories is 150 usable examples, preferably 200 where feasible; track the reject class separately. See docs/photo_protocol.md for the reported instructor clarification and collection plan.

## Label cross-check

Randomly sample 50 eligible images taken by teammates (Kevser and/or Darya), without replacement; record the seed, original label, proposed correction, human-confirmed label, and final action. Anika verifies the photos independently using contact sheets where practical. Correct confirmed errors in the private working dataset before freeze. Record the actual number of changed labels and separately record excluded unresolved cases. AI suggestions are not human review.

Status: the 50-image review register is complete; the wider audit has 211 distinct review entries and 78 documented student-input decisions. The final student archive records 622 retained and 119 changed approved labels. Do not equate AI-only review decisions with independent human verification; preserve the detailed private review register.

## Metadata and split method

Recover available capture data from original files; record generalized location and lighting, using explicit unknown/inferred values when needed. Use a conservative session/collector grouping when exact timing is unavailable. Related photos of the same object or bin must share a group; duplicate detection and grouping should cover the full combined dataset, including online sources. Keep uncertain groups together rather than inventing session boundaries. Hold out entire collectors or sessions from training and tuning. Aiming for 70/15/15 is a planning choice, not a requirement; group integrity and class coverage take precedence. Reserve real original photographs for validation/test wherever feasible; supplementary online images should primarily be in training. Choose model configurations and thresholds on validation only, and use the held-out test once for final evaluation. The official stress set is separate, collected after freeze.

Before handover, validate unique image paths, legal class names, file existence, non-overlapping groups and train/val/test partitions, class representation, and consistency of metadata and split labels. Freeze and retain the dataset version and exact split files privately for reproducibility. Report class imbalance using actual per-class counts; if needed, coordinate train-only class weighting/sampling or augmentation with Kevser. Never rebalance or augment the held-out evaluation sets.

## Frozen dataset versions (2026-12-13)

**Full is the primary dataset for all mandatory modeling, evaluation and deployment. Compact is an optional additional dataset-composition comparison, not a required experiment or a condition for completing Full.**

The 741 approved student photographs are unchanged between variants. The fixed student split is 461 train, 107 validation and 173 test. All supplementary online images are assigned only to training. Full includes 3,694 eligible online photographs from the earlier curated RealWaste 1 and 2 archives (3,493 and 201 respectively); Compact includes 402 selected online photographs (301 and 101 respectively). No model result was used to define these splits.

| Class | Student | Full train | Compact train | Val (both) | Test (both) | Full total | Compact total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| paper | 149 | 1065 | 109 | 25 | 16 | 1106 | 150 |
| plastic | 200 | 1046 | 125 | 48 | 27 | 1121 | 200 |
| metal | 59 | 828 | 129 | 7 | 14 | 849 | 150 |
| glass | 56 | 445 | 125 | 2 | 23 | 470 | 150 |
| electronics | 114 | 69 | 69 | 5 | 44 | 118 | 118 |
| organic | 35 | 425 | 129 | 13 | 8 | 446 | 150 |
| municipal | 19 | 69 | 69 | 3 | 3 | 75 | 75 |
| other | 109 | 208 | 108 | 4 | 38 | 250 | 150 |
| Total | 741 | 4155 | 863 | 107 | 173 | 4435 | 1143 |

The 150-total-image target is not met for electronics (32 short) and municipal (75 short). The written original-photo rule is more restrictive than these totals; use online supplementation only with instructor authorization and state the actual original counts. Do not create labels to meet quotas. The small Glass and Municipal validation supports limit reliable per-class inference. Keep complete inferred session/collector blocks together; the test uses multiple complete connected session blocks rather than a literal single session, which requires instructor confirmation if interpreted strictly. Balance/augment training only and select on validation macro-F1. Compare identical held-out sets only at final evaluation.

The 53-photo supplied supplementary stress collection remains separate. Seventeen overlapping RealWaste source images were withheld from online training. Conservative source/hash/perceptual checks found no remaining stress/student or stress/training overlap, but cannot prove every physical relationship. The collection includes previously sourced images, not 50 new post-freeze student photos; the written stress requirement needs instructor-approved exception or additional new collection.

## Private data access

The public GitHub repository contains code and non-sensitive documentation. The full dataset, manifests containing student information, and any restricted photos are stored in authorized private team storage; do not publish classmates' images without permission. The required runtime filenames are local paths under `data/images/`. Authorized teammates should clone the repository, obtain the exact frozen dataset and accompanying metadata/split CSVs privately, place images and CSVs in the documented paths, and verify the inventory before training. The final archives, input provenance, private split/review files, and code are in a restricted Google Drive folder controlled by Anika; request authorized access from her. The Drive layout separates `01 Datasets/01 Full - MAIN DATASET`, `02 Compact - OPTIONAL COMPARISON`, `03 Student Only - MASTER`, and `04 Stress - SEPARATE EVALUATION`. The inventory is in `01 Datasets`; `02 Split and Reproducibility` contains the private split register and reproduction bundle; `03 Code and Colab Setup` contains the scripts and setup notebook. Part 01 contains documentation; extract all parts of the chosen variant into one clean directory. Future Full and Compact run outputs belong in their separate results folders. The supplied stress archive is separate. Do not place public access tokens or private sharing URLs in this repository.

## Preprocessing

Keep original-quality working copies; no manual resizing is needed. The shared implementation in `src/data_utils.py` corrects orientation, converts to RGB, resizes to 224 × 224, scales pixels and applies ImageNet channel normalization from `src/config.py`. Use compatible deterministic preprocessing during evaluation and deployment.

## Reproduce / load a variant

The public repository deliberately retains header-only metadata and split templates; use the actual private CSVs from the chosen archive, not these templates. Do not commit the extracted records. The default data location is unchanged; set `WASTE_DATA_DIR` to an external extracted directory to select a variant without replacing tracked files.

```bash
python scripts/prepare_dataset.py --folder /path/to/private/project-root --variant Full --output /path/to/full/data
export WASTE_DATA_DIR=/path/to/full/data
```

The [Colab setup notebook](../notebooks/Prepare_Full_or_Compact_Colab.ipynb) defaults to Full. Copy its setup cells into the actual training notebook and run them in the same Colab runtime as training. Each researcher should use a separate notebook copy, runtime and output directory. Set the environment variable before importing config. The script supports both the organized and old flat archive layout, checks archive SHA-256, class order, image inventory and fixed student assignments, and can verify an existing extracted copy with `--verify-only`.

The original grouped student-split algorithm is available in `scripts/build_student_split.py` (public report text omits named session details). The exact private split plan, recovery records and original reproduction script are in the private reproduction bundle. `scripts/build_full_compact.py` (Pillow, NumPy, SciPy) recreates the variants from the earlier curated online ZIP, frozen student ZIP and stress ZIP. No random split is needed. The prebuilt Full archives are ready for modeling; rebuilding is optional.

## Optional comparison protocol

Kevser should proceed with the required Full experiments. If time permits, Anika may copy one exact Full reference modeling notebook/configuration, change only the dataset variant to Compact, and compare on the identical validation set. Match architecture, pretrained initialization, train-only augmentation, deterministic evaluation preprocessing, loss, optimizer, learning rate, scheduler, class-balancing rule, batch size, seed and checkpoint-selection rule. Agree on the epoch/optimizer-step budget and log actual steps, training time and validation macro-F1, accuracy and per-class support/results. Equal epochs give Full more optimizer steps. The comparison changes online quantity and composition, not quantity alone. A single matched seed is exploratory; use repeated matched seeds if feasible. Do not use the test set for comparison/tuning or delay required modeling; keep Full as the main project dataset and save optional Compact results separately. The course's required model runs, ablations, final test, uncertainty threshold and deployment remain separate team obligations.
