# Contribution log

| Date | Person | What was done | Files / commits |
| --- | --- | --- | --- |
| 2026-12-12 | Anika Fairooj Parisa | Prepared the eight-class taxonomy, intended use and risks, class definitions, collection and privacy protocol, naming/source policy, and grouped-split plan with AI assistance. | data/classes.txt; docs/class_definitions.md; docs/photo_protocol.md; data/README.md |
| 2026-12-12 | Anika Fairooj Parisa | Established data privacy exclusions and documented authorized private dataset access. | .gitignore; data/README.md |
| 2026-12-13 | Anika Fairooj Parisa | Curated and reviewed the student dataset using a unified disposal-based policy with AI assistance; preserved 741 approved originals, 119 changed labels, 78 documented human-input decisions, metadata and source audits. | Private dataset manifest and review registers |
| 2026-12-13 | Anika Fairooj Parisa | Established and verified fixed grouped student split; built Full (4,435) and Compact (1,143) with identical evaluation sets; reserved 17 online source images for separate supplementary stress evaluation. | scripts/build_full_compact.py; scripts/prepare_dataset.py; data/README.md |
| 2026-12-13 | Anika Fairooj Parisa | Organized restricted dataset handover, prepared and locally verified the Full/Compact extraction script, provided Colab setup and reproducible split logic; Full is primary, Compact optional. | scripts/prepare_dataset.py; scripts/build_student_split.py; notebooks/Prepare_Full_or_Compact_Colab.ipynb; data/README.md |

Remaining: authorized team access, confirmation of instructor exceptions for online data / stress and multiple-session holdout, class shortages, required Full model experiments and validation-based model selection, final report and fresh-clone execution. Detailed contributor and photograph-level records remain private. AI assistance was used for curation, code and documentation; distinguish human-confirmed review from AI suggestions.
