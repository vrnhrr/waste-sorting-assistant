# Data (owner: Anika)

- `images/`: main dataset photos. No faces, no people, no personal information visible.
- `stress/`: stress-set photos (at least 50), taken after the main dataset is frozen.
- `classes.txt`: class names, one per line, in model output order.
- `metadata.csv`: one row per image: `filename,collector,session,device,location,lighting,label`.
- `splits.csv`: one row per image: `filename,label,split` where split is `train`, `val` or `test`.
  The split is by collector or session, never by random image. The test set is not used until the final evaluation.

## File naming rule

TODO (Anika)

## Label cross-check

TODO (Anika): sample of 50 images re-checked by a second team member, number of labels changed.

## Images per class per split

TODO (Anika)

| Class | Train | Val | Test |
| --- | --- | --- | --- |
