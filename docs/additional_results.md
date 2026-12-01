# Additional reported results

These summaries come from the manuscript's recorded results. They complement the machine-readable tables in the results directory.

## Stability and full-set fidelity

| OpenCLIP condition | Runs | Mean ASR (%) | ASR sample SD (pp) | Mean run SSIM | SSIM sample SD |
|---|---:|---:|---:|---:|---:|
| Fixed Perlin field | 5 | 75.39 | 0.83 | 0.8933 | 0.0011 |
| Varied Perlin and search seeds | 5 | 74.97 | 1.01 | 0.8929 | 0.0015 |

The full-set SSIM results below use 300 images and give means and sample standard deviations.

| Source classifier | IRFP | Matched Fog |
|---|---:|---:|
| OpenAI CLIP | 0.8941 ± 0.0152 | 0.8936 ± 0.0140 |
| EVA-CLIP | 0.8918 ± 0.0161 | 0.8912 ± 0.0148 |
| OpenCLIP, exploratory | 0.8931 ± 0.0158 | 0.8925 ± 0.0144 |

## Language outputs and human audit

Semantic VQA counts 1,082 correct responses on clean inputs and 645 on IRFP inputs, out of 1,800 per condition. For LLaVA-1.6, semantic correctness changes from 165 to 36 out of 300. Strict correctness changes from 152 to 31 out of 300, a 40.33 percentage-point reduction. The 129 correct-to-incorrect semantic transitions include 36 category substitutions, 76 foreground omissions, and 17 errors of count or spatial relation. No answer changes from incorrect to correct under semantic scoring in this breakdown.

The scoring audit uses 60 images, two per class and ten per target, sampled with seed 42. Clean, Matched Fog, TOUAP, and IRFP yield 240 captions and 240 answers. The two blinded annotators have a caption Pearson correlation of 0.934 and agree on 233 of 240 VQA judgments (Cohen's kappa 0.941). GPT-4o scores have Pearson correlation 0.912 and Spearman correlation 0.896 with mean human caption scores. After third-annotator adjudication, the GPT-4o VQA labels agree on 231 of 240 judgments (kappa 0.924).

Adapted AdvHaze's headline generation results are 55.42 caption points and 46.83% semantic VQA accuracy (843 of 1,800). In the exploratory OpenCLIP transfer, IRFP and Matched Fog yield caption means of 53.82 and 62.94 and semantic VQA accuracies of 44.50% and 57.22%, respectively. The magnitude of the drop is smaller than under the main within-family pairing.

## Sensor checks and ablation interpretation

The clean-correct frames in DSERT-RoLL comprise 96 of 135 vehicles, 65 of 95 pedestrians, and 42 of 70 bikes. The equal-weight mean of sequence ASRs is 69.34%, with sample SD 5.86 percentage points. See the pooled count CSV for the shared denominator and all baseline counts.

In Table IV, the row-based variant estimates the path length within each atmospheric layer from image row. The full model obtains the path length from geometric ray–layer intersections. On the paired clean-correct OpenCLIP set, the comparison records 16 full-only and 3 variant-only successes. Modality-Agn. is the three-parameter, single-layer variant based on adapted AdvHaze. The nominal dimension counts the parameters in a variant's search space. The active dimension counts those that can change the rendered output within the allowed range under that variant's geometry.

The fixed intermediate fidelity weight, 0.35, gives 72.77% ASR and 0.8612 SSIM. Table IV records the other weights and the paired comparisons. The exact tests address differences in ASR. SSIM is reported separately as a fidelity outcome.

In the fixed-depth condition, the ray endpoint ceiling of 19.66 m is below the 20 m lower bound for the haze-layer height and leaves that dimension inactive. Under canonical geometry, the ceiling is 45.30 m. The selected heights have median 34.6 m and interquartile range of 26.8–43.1 m. Of 191 selections, 152 lie at or below the canonical ceiling and 39 above it. Using each image's retained ray lengths, 124 selections actually truncate rays within the haze layer. For the other 28 selections at or below the canonical ceiling, their image-specific geometry leaves the ray lengths saturated.
