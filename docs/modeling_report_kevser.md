# Model Development and Experimental Evaluation

## Baseline and Transfer Learning

A small CNN trained from scratch was implemented as
the baseline. Its mean validation accuracy was 26.48%,
with a macro-F1 score of 9.78%.

Transfer learning using pretrained ResNet18 improved
performance considerably. The frozen feature extractor
achieved 45.48% accuracy and 28.38% macro-F1.

Partial fine-tuning achieved 46.11% accuracy but reduced
macro-F1 to 25.79%, suggesting that fine-tuning did not
improve balanced classification performance.

## Ablation Studies

Three controlled ablations were evaluated using seeds
42, 123 and 2026.

Data augmentation increased mean validation macro-F1
by 7.51 percentage points, supporting the hypothesis
that augmentation improves generalization.

Increasing weight decay produced no measurable
improvement. Cosine learning-rate scheduling reduced
mean macro-F1 by 0.34 percentage points.

## Additional Model Improvements

Several additional approaches were investigated,
including class weighting, further fine-tuning,
student-only training, EfficientNet-B0 and
domain-balanced sampling.

Domain-balanced sampling targeted approximately equal
sampling from student-collected and online training
images to reduce domain imbalance.

The extended domain-balanced ResNet18 configuration
achieved mean validation accuracy of 52.96% and
macro-F1 of 39.91% across three seeds.

## Updated Model Selection

The selected Full-dataset checkpoint used seed 2026
and achieved validation accuracy of 57.94% and
macro-F1 of 42.79%.

Compared with the original selected checkpoint,
validation accuracy increased by 5.60 percentage
points and macro-F1 by 5.34 percentage points.

The Full checkpoint was selected based on its
individual validation macro-F1. The Compact dataset
achieved a slightly higher mean validation macro-F1
across seeds, indicating a model-selection trade-off.

## Test and Stress Evaluation

The updated model achieved 38.15% test accuracy
and 33.67% test macro-F1 on 173 images.

On the separate stress set of 53 images, accuracy
was 33.96% and macro-F1 was 30.92%.

The model demonstrated limited generalization to
unseen student-collected images. Metal and municipal
classes achieved zero test recall.

## Error Analysis

All 107 incorrect test predictions were categorized
through manual visual inspection.

The most frequent error categories were class
ambiguity (33), material confusion (31), and object
recognition failure (26).

Other errors involved multiple objects (10),
background interference (4), and image quality (3).

The most frequent confusion pairs were electronics
classified as plastic (14), glass classified as
plastic (11), and other classified as plastic or
paper (10 each).

## Grad-CAM Analysis

Grad-CAM was applied to 10 correct and 10 incorrect
predictions.

Among correct predictions, six focused on the object,
three showed mixed attention and one focused on the
background.

Among incorrect predictions, seven focused on the
object, two showed mixed attention and one focused
on the background.

These observations suggest that classification errors
cannot be attributed solely to background interference.

## Limitations and Conclusion

The experiments demonstrated that transfer learning,
augmentation and domain-balanced sampling improved
validation performance compared with the baseline.

However, class imbalance, domain differences,
limited evaluation samples and visually ambiguous
categories remain significant challenges.

Additional improvements were investigated after the
initial test evaluation. Therefore, the updated test
results represent exploratory follow-up evaluation,
rather than an independent untouched final test.

The post-freeze collection timing of the stress set
has not been verified.

Further improvements should focus on collecting
representative student images, improving minority-class
coverage and obtaining a new independent test set.