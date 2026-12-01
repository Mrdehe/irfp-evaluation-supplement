# Evaluation protocol

This note expands the experimental settings reported in Sections III and IV of the accompanying manuscript, providing additional protocol details and counts omitted from the main text for space. Use the cited dataset and model sources to locate the original assets.

## Controlled data

| Partition | Composition and use |
|---|---|
| Development | 500 COCO train2014 images, selected with seed 17. The development criterion maximizes OpenCLIP ASR at mean infrared SSIM of at least 0.89. |
| Test | 300 COCO val2014 images, selected with seed 42, ten per candidate class. The primary bounding box occupies at least 10% of the image. Images have no annotations from the other 29 candidate classes. |
| Adaptation | Ten distinct 5,000-image COCO train2014 subsets, one per classifier or generative configuration. The 50,000 IDs are disjoint from the development and test sets. Each image has two thermal-filtered captions. |

A pretrained sRGB-TIR model produces 224 × 224 thermal images. Each test image has five COCO captions. Visible-only color and text descriptions are removed from the references.

The candidate classes are airplane, bear, bench, bicycle, bird, boat, bus, car, cat, chair, cow, dog, elephant, fire hydrant, giraffe, horse, motorcycle, person, potted plant, sheep, skateboard, stop sign, suitcase, surfboard, traffic light, train, truck, umbrella, vase, and zebra.

The question set contains 297 VQA v2 questions and three instances of “What is the main object in this thermal image?” Color recognition and reading questions are excluded. VQA references accept the majority response from ten annotators and alternatives with at least three votes. The template questions use the class label. Two annotators checked objects and relations against the clean thermal inputs and filtered references.

Dataset citations are Lin et al., [Microsoft COCO](https://cocodataset.org/#download) (ECCV 2014), and Goyal et al., [VQA v2](https://visualqa.org/download.html) (CVPR 2017). The [sRGB-TIR implementation](https://github.com/RPM-Robotics-Lab/sRGB-TIR) is from Lee et al., *Edge-guided multi-domain RGB-to-TIR image translation* (ICRA 2023).

## Model versions and thermal adaptation

| Role | Configuration | Checkpoint identifier reported in the manuscript |
|---|---|---|
| Classifier | OpenAI CLIP ViT-L/14 | openai/clip-vit-large-patch14 |
| Classifier | OpenCLIP ViT-B/16 | CLIP-ViT-B-16-laion2B-s34B-b88K |
| Classifier | MetaCLIP ViT-L/14 | metaclip-l14-fullcc2.5b |
| Classifier | EVA-CLIP ViT-G/14 | BAAI/EVA01-CLIP-g-14-plus |
| Generator | LLaVA-1.5 7B | llava-1.5-7b-hf |
| Generator | LLaVA-NeXT v1.6, Mistral-7B | llava-v1.6-mistral-7b-hf |
| Generator | OpenFlamingo 3B | OpenFlamingo-3B-vitl-mpt1b |
| Generator | BLIP-2 ViT-L, FlanT5-XL | LAVIS blip2_pretrain_flant5xl_vitL |
| Generator | BLIP-2 ViT-G, FlanT5-XL | LAVIS blip2_pretrain_flant5xl |
| Generator | InstructBLIP, FlanT5-XL | LAVIS instructblip_flant5xl |

Thermal adaptation uses LoRA with rank 16, scaling parameter 32, and dropout 0.05. Classifiers adapt the query, key, value, and output projections of visual attention using symmetric InfoNCE. Generators adapt attention and projector or Q-Former linear layers using next-token cross-entropy with a frozen language backbone. Adaptation uses five AdamW epochs at a learning rate of 0.0001 with cosine decay, 5% warmup, weight decay 0.01, and batch size 64. All models are frozen after adaptation.

The recorded task prompts are:

- Classification — “a thermal infrared photo of a {class}”
- Captioning — “Describe the objects and spatial layout in this thermal infrared image in one concise sentence.”
- VQA — “{question} Answer concisely in a few words.”

Greedy generation uses temperature zero and one beam, with 64 captioning tokens or 16 VQA tokens. The main transfer protocol pairs the four ViT-L targets with OpenAI CLIP and the two ViT-G targets with EVA-CLIP. The exploratory protocol uses OpenCLIP ViT-B/16 as source for all six targets.

## Search settings and controls

These settings follow the notation of the accompanying manuscript. The bounds of $\Theta$ follow the parameter order in Eq. (1).

| Parameter | Search range |
|---|---|
| $v_{\mathrm{fog}}$ | 15–250 m |
| $v_{\mathrm{haze}}$ | 30–400 m |
| $h_{\mathrm{fog}}$ | 1.5–18 m |
| $h_{\mathrm{haze}}$ | 20–90 m |
| $L_{\mathrm{path}}$ | 0.15–0.85, normalized intensity |
| $h_{\mathrm{ref}}$ | 1–8 m |

IRFP uses CMA-ES with a population of $P=14$. The fixed-budget comparison uses $T=60$ generations and 840 classifier queries per image. The ablations use $T=90$ generations and 1,260 queries per configuration on 191 initially correct OpenCLIP images. The full configuration uses confidence-gated SSIM weighting. The per-image seed is $42+i$, where $i$ is the image index. The five-run stability check uses $42+1000r+i$ for runs $r=0,\ldots,4$. Table I reports run $r=0$.

### Baselines

- **Unified Patch** uses eight control points and a uniform intensity. **TOUAP** uses eight vertices of a nine-grid octagon and an $18\times18$ grayscale grid. Both use particle swarm optimization with $P=14$ and $T=60$. Initialization uses the primary bounding-box center and mean box intensity, with a 5% image-area cap ($50\times50$ pixels for the $224\times224$ inputs).
- **Adapted AdvHaze** searches a visibility scale $V\in[15,300]$ m, normalized path contribution $A_0\in[0.15,0.85]$, and vertical reference $h_{\mathrm{ref}}\in[1,8]$ m using CMA-ES. It uses the ground-truncated distance $d$ from Eq. (2) and thermal rendering in Eq. (4) with $\tau=\operatorname{clip}(3.912d/V,0,4.5)$ and $L_{\mathrm{path}}=A_0$.
- **Random Search** uses 840 uniform draws from $\Theta$. **Matched Fog** uses 20 uniform draws and selects the candidate whose SSIM is closest to the IRFP output for the same image.

### Layer propagation ablation

The row-based ablation replaces the geometric length in layer $a$ with

$$
\ell_a^{\mathrm{2D}} =
d\,\operatorname{clip}\!\left(
\frac{h_a-h_{\mathrm{ref}}(1-r/H)}{h_a},0,1
\right),
$$

where $r$ is the image row, $H$ is the image height, and $h_a$ is the height of layer $a$.

## Metrics

Classification attack success rate (ASR) is the fraction of initially correct inputs that the classifier labels incorrectly after perturbation. For the four classifiers in Table I these subsets contain 204, 191, 192, and 202 images in column order. Captioning and VQA each use all 300 images for every target.

Fidelity is reported as single-channel infrared SSIM and replicated-channel AlexNet LPIPS. Figure 3 uses the clean-correct OpenCLIP subset. The note under Table III reports full-set SSIM for the transfer population.

Captioning uses cached text-only GPT-4o judgments (gpt-4o-2024-08-06, temperature zero, seed 42). Five references are used, with 40 score points for objects, 30 for layout/action, and 30 for context. VQA normalization lowercases answers, removes articles and punctuation, and normalizes numbers. Semantic evaluation adds a text-only equivalence judgment for non-identical normalized strings. Strict evaluation uses normalized exact matching. The manuscript records successful parsing for all cached VQA answers, with no empty outputs or refusals.

## Sensor subset

The source is the Fog subset of Cho et al., [DSERT-RoLL](https://jeongyh98.github.io/dsert-roll/) (CVPR 2026). The original subset has 32 sequences and 3,282 frames. Two short sequences of 38 and 44 frames were excluded. Ten frames were selected from each of 30 remaining sequences. Box annotations from `label.pkl` are projected into the rectified 640 × 512 left thermal images using the supplied LiDAR-to-camera calibration and rectified intrinsics. Box eligibility requires a nonoccluded annotation with projected area at least 32² pixels. The five-frame stride starts at the first eligible frame (index 0–5). Nearest-eligible selection within disjoint ±2-frame windows yielded 284 direct hits and 16 replacements, with every window filled. The largest eligible box defines the label and a 1.5× square crop. Crops are clamped without padding and resized to 224 × 224, with adjusted camera intrinsics. The final counts are 135 vehicles, 95 pedestrians, and 70 bikes.

These comparisons use digitally modified versions of recorded thermal frames. The pooled result counts classification changes among frames classified correctly in their original form. The sequence-equal sensitivity check averages the sequence-specific rates with equal weight.

## Statistical units

Intervals are 95% nonparametric percentile bootstrap intervals from 10,000 resamples with seed 42. The generative analysis resamples whole image blocks, preserving pairing across methods and targets. The sensor analysis resamples whole sequences and recomputes pooled ASR from the sum of success counts divided by the sum of initially correct counts. Table IV uses a two-sided exact McNemar test on discordant pairs, followed by Holm adjustment over six comparisons.
