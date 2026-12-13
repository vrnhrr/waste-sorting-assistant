# Model Card — Smart Waste-Sorting Assistant

## Model information

- Contributor: Kevser
- Architecture: ResNet18
- Selected configuration: domain_balanced_extended
- Selected seed: 2026
- Framework: PyTorch
- Input size: 224 x 224 RGB
- Number of classes: 8
- Classes: paper, plastic, metal, glass, electronics,
  organic, municipal, other

## Dataset

The Full dataset contains 4,435 images:
- Training: 4,155
- Validation: 107
- Test: 173

The predefined dataset splits were preserved.
A separate stress set contains 53 images.

Training includes student-collected and online images.
Validation and test images are student-collected.

## Preprocessing

- RGB conversion
- Resize to 224 x 224
- ImageNet normalization
- Mean: [0.485, 0.456, 0.406]
- Standard deviation: [0.229, 0.224, 0.225]
- Training augmentation for selected configurations

## Training methodology

A small CNN trained from scratch was used as the baseline.
Transfer learning was investigated using frozen and
partially fine-tuned ResNet18 models.

Three controlled ablations investigated augmentation,
weight decay and cosine learning-rate scheduling.

The main experiments were repeated using seeds
42, 123 and 2026.

## Baseline and transfer learning results

Values are proportions between 0 and 1.
Spread is reported as standard deviation.

| experiment            |   seeds |   accuracy_mean |   accuracy_std |   macro_f1_mean |   macro_f1_std |   training_time_mean |
|:----------------------|--------:|----------------:|---------------:|----------------:|---------------:|---------------------:|
| ablation_augmentation |       3 |          0.4984 |         0.0235 |          0.3588 |         0.0203 |              138.643 |
| ablation_weight_decay |       3 |          0.4548 |         0.0143 |          0.2838 |         0.0309 |              129.693 |
| transfer_frozen       |       3 |          0.4548 |         0.0143 |          0.2838 |         0.0309 |              130.997 |
| ablation_scheduler    |       3 |          0.4424 |         0.0143 |          0.2803 |         0.0238 |              130.423 |
| transfer_finetuned    |       3 |          0.4611 |         0.0143 |          0.2579 |         0.011  |              260.883 |
| baseline              |       3 |          0.2648 |         0.0328 |          0.0978 |         0.0049 |              280.007 |

## Ablation studies

| experiment            |   seeds |   mean_f1_improvement |   std_f1_improvement | verdict                             | change                                | hypothesis                                                                             |
|:----------------------|--------:|----------------------:|---------------------:|:------------------------------------|:--------------------------------------|:---------------------------------------------------------------------------------------|
| ablation_augmentation |       3 |                0.0751 |               0.0355 | Hypothesis supported on average     | Enable data augmentation              | Augmentation improves validation macro-F1 by reducing sensitivity to image conditions. |
| ablation_scheduler    |       3 |               -0.0034 |               0.0125 | Hypothesis not supported on average | Enable cosine learning-rate scheduler | Gradually reducing the learning rate improves validation macro-F1.                     |
| ablation_weight_decay |       3 |                0      |               0      | Hypothesis not supported on average | Weight decay from 0.0001 to 0.01      | Stronger regularization reduces overfitting and improves validation macro-F1.          |

Data augmentation improved mean validation macro-F1.
Increasing weight decay produced no improvement.
The cosine scheduler slightly reduced mean macro-F1.

## Additional improvement experiments

Additional experiments investigated class weighting,
fine-tuning, student-only training, EfficientNet-B0
and domain-balanced sampling.

Domain-balanced sampling was used to reduce the
dominance of online training images by targeting
approximately equal student and online sampling.

The selected model uses:
- Pretrained ResNet18
- Frozen feature extractor
- Trainable classification head
- Data augmentation
- Domain-balanced sampling
- Batch size: 64
- Learning rate: 0.001
- Weight decay: 0.0001
- Maximum epochs: 15
- Early stopping
- No learning-rate scheduler

## Extended domain-balanced results

|   seed |   epochs |   val_accuracy |   val_macro_f1 |   training_seconds |
|-------:|---------:|---------------:|---------------:|-------------------:|
|     42 |       12 |         0.5327 |         0.3945 |             616.98 |
|    123 |        7 |         0.4766 |         0.3747 |             353.07 |
|   2026 |        8 |         0.5794 |         0.4279 |             406    |

Mean validation accuracy:
0.5296
+/- 0.0515

Mean validation macro-F1:
0.3991
+/- 0.0269

## Model selection

The original selected model was augmentation-based
ResNet18, seed 2026.

The updated Full-dataset checkpoint was selected
using the highest individual validation macro-F1
among the investigated candidates.

The Compact dataset achieved a slightly higher
mean validation macro-F1 than the extended Full
configuration, although the selected Full checkpoint
achieved the higher individual validation macro-F1.

## Updated checkpoint performance

| Evaluation | Accuracy | Macro-F1 |
|---|---:|---:|
| Validation | 57.94% | 42.79% |
| Test | 38.15% | 33.67% |
| Stress | 33.96% | 30.92% |

## Evaluation protocol limitation

The initial test evaluation occurred before the
additional improvement experiments. Therefore,
the updated test results must be treated as
exploratory follow-up results rather than a new,
independent, untouched final test evaluation.

## Error analysis

107 of 173 test predictions were incorrect.

| Error category | Count |
|---|---:|
| Class ambiguity | 33 |
| Material confusion | 31 |
| Object recognition failure | 26 |
| Multiple objects | 10 |
| Background interference | 4 |
| Image quality | 3 |

The categories were assigned through manual visual
inspection and involve subjective judgment.

The largest confusion pairs were:
- Electronics predicted as plastic: 14
- Glass predicted as plastic: 11
- Other predicted as plastic: 10
- Other predicted as paper: 10 (tied)

## Grad-CAM analysis

20 examples were inspected:
10 correct and 10 incorrect predictions.

| Attention | Correct | Incorrect |
|---|---:|---:|
| Object | 6 | 7 |
| Mixed | 3 | 2 |
| Background | 1 | 1 |

Incorrect predictions frequently focused on the
object itself, suggesting that errors were not
solely caused by background interference.

## Limitations

- Class imbalance and limited minority-class examples.
- Domain differences between online and student images.
- Small validation and test sets.
- Ambiguous and visually similar waste categories.
- Zero test recall for metal and municipal classes.
- Limited generalization to stress conditions.
- Stress-set post-freeze collection timing is unverified.
- Repeated test evaluation limits independent assessment.

## Intended use

Educational waste classification and sorting assistance.

The model is not suitable for fully autonomous waste
sorting or safety-critical decisions. Uncertain
predictions should receive human verification.

## Privacy

Private student photographs and image-level metadata
must not be published in the public repository.
Only approved code and aggregate results are shared.
