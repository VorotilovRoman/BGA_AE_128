# Offline audit (exploratory TEST only)

No training, inference or selection on TEST. Size bands are original image pixels, not percent of ball area. Causes of FP/FN cannot be proven from CSV alone.

| Run | L | VAL F1 | TEST F1 | F2 | FP | FN | ROI missed fraction |
|---|---:|---:|---:|---:|---:|---:|---:|
| Deep | 32 | 0.5954 | 0.5776 | 0.4839 | 16 | 120 | 0.0040 |
| Deep | 128 | 0.6636 | 0.5962 | 0.5962 | 86 | 86 | 0.0071 |
| Quick | 8 | 0.4637 | 0.4706 | 0.3810 | 21 | 141 | 0.0002 |
| Quick | 16 | 0.4667 | 0.4656 | 0.3761 | 21 | 142 | 0.0001 |
| Quick | 32 | 0.5055 | 0.5113 | 0.4167 | 17 | 134 | 0.0002 |
| Quick | 64 | 0.5000 | 0.5033 | 0.4074 | 16 | 136 | 0.0000 |
| Quick | 128 | 0.4992 | 0.5032 | 0.4110 | 19 | 135 | 0.0001 |
| Quick | 256 | 0.5143 | 0.4903 | 0.4004 | 21 | 137 | 0.0000 |
| Standard | 8 | 0.5142 | 0.5234 | 0.4375 | 24 | 129 | 0.0040 |
| Standard | 16 | 0.5265 | 0.5263 | 0.4418 | 25 | 128 | 0.0040 |
| Standard | 32 | 0.5954 | 0.5776 | 0.4839 | 16 | 120 | 0.0040 |
| Standard | 64 | 0.5714 | 0.5607 | 0.4688 | 18 | 123 | 0.0040 |
| Standard | 128 | 0.5853 | 0.5775 | 0.4907 | 21 | 118 | 0.0040 |
| Standard | 256 | 0.5752 | 0.5758 | 0.4902 | 22 | 118 | 0.0040 |

## Paired reference outcomes

| Run | Both TP | Only L32 | Only L128 | Both FN |
|---|---:|---:|---:|---:|
| Quick | 70 | 9 | 8 | 126 |
| Standard | 87 | 6 | 8 | 112 |
| Deep | 80 | 13 | 47 | 73 |
