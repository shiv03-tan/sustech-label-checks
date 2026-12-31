# SUSTech-SYSU label checks

Small scripts for summarising the labels of the public SUSTech-SYSU retinal image dataset. Work in progress.

Run both from the unzipped dataset folder, which contains `originalImages`, `exudateLabels` and `odFoveaLabels`.

| File | Purpose |
|---|---|
| `check_labels.py` | Cross-tabulates the three grading columns (needs pandas) |
| `macula_check.py` | Measures the distance from the fovea to the nearest hard exudate, in disc diameters |

The dataset is not included here. Please cite: Lin L, Li M, Huang Y, et al. The SUSTech-SYSU dataset for automated exudate detection and diabetic retinopathy grading. Scientific Data. 2020;7.
