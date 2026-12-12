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

Status: pending human verification. Final sample count, changed labels and agreement rate: pending.

## Metadata and split method

Recover available capture data from original files; record generalized location and lighting, using explicit unknown/inferred values when needed. Use a conservative session/collector grouping when exact timing is unavailable. Related photos of the same object or bin must share a group; duplicate detection and grouping should cover the full combined dataset, including online sources. Keep uncertain groups together rather than inventing session boundaries. Hold out entire collectors or sessions from training and tuning. Aiming for 70/15/15 is a planning choice, not a requirement; group integrity and class coverage take precedence. Reserve real original photographs for validation/test wherever feasible; supplementary online images should primarily be in training. Choose models and thresholds on validation only, and use the held-out test once for final evaluation. The official stress set is separate, collected after freeze.

Before handover, validate unique image paths, legal class names, file existence, non-overlapping groups and train/val/test partitions, class representation, and consistency of metadata and split labels. Freeze and retain the dataset version and exact split files privately for reproducibility. Report class imbalance using actual per-class counts; if needed, coordinate train-only class weighting/sampling or augmentation with Kevser. Never rebalance or augment the held-out evaluation sets.

## Images per class per split

Pending final image review, online supplementation, metadata and grouped splitting. Counts are not yet measured and are not presented as completed.

| Class | Original | Online | Train | Val | Test | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| paper | pending | pending | pending | pending | pending | pending |
| plastic | pending | pending | pending | pending | pending | pending |
| metal | pending | pending | pending | pending | pending | pending |
| glass | pending | pending | pending | pending | pending | pending |
| electronics | pending | pending | pending | pending | pending | pending |
| organic | pending | pending | pending | pending | pending | pending |
| municipal | pending | pending | pending | pending | pending | pending |
| other | pending | pending | pending | pending | pending | pending |
| Total | pending | pending | pending | pending | pending | pending |

## Private data access

The public GitHub repository contains code and non-sensitive documentation. The full dataset, manifests containing student information, and any restricted photos are stored in authorized private team storage; do not publish classmates' images without permission. The required runtime filenames are local paths under `data/images/`. Authorized teammates should clone the repository, obtain the exact frozen dataset and accompanying metadata/split CSVs privately, place images and CSVs in the documented paths, and verify the inventory before training. The exact authorized location and dataset version are pending handover. The stress set will be delivered separately. Do not place public access tokens or private sharing URLs in this repository.

## Preprocessing

Keep original-quality working copies; no manual resizing is needed. The shared implementation in `src/data_utils.py` corrects orientation, converts to RGB, resizes to 224 × 224, scales pixels and applies ImageNet channel normalization from `src/config.py`. Use compatible deterministic preprocessing during evaluation and deployment.
