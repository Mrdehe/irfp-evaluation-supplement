# IRFP evaluation supplement

This evaluation supplement accompanies *Physics-Guided Fog Attacks on Infrared Vision-Language Models*. It contains the protocol for Infrared Fog Probe (IRFP), aggregate results for Tables I–IV, and Figure 3 data. Its scripts audit the reported statistics and redraw the fidelity comparison from the reported values.

## Verify the reported numbers

From the repository root, use Python 3.10 or later to verify the package SHA-256 hashes and audit the reported values. This command uses only the Python standard library.

~~~bash
python analysis/check_results.py --verify-files
~~~

The expected headline checks are 72.74% mean classification ASR for IRFP, 1,082 versus 645 semantic VQA answers correct out of 1,800, six paired tests in Table IV, and 69.46% pooled ASR on DSERT-RoLL. The audit reconstructs counts from rounded percentages only where the reported denominator gives a unique integer. For captioning, it allows the rounding uncertainty of the printed means.

To verify a copy of the companion manuscript along with the package, pass its PDF path.

~~~bash
python analysis/check_results.py --paper "path/to/manuscript.pdf"
~~~

## Replot Figure 3 values

The replot shows the six reported method rows on independent SSIM and LPIPS axes.

~~~bash
python -m pip install -r requirements-plot.txt
python analysis/replot_fidelity.py
~~~

The script saves the result as `build/fig3_replot.png`. The paper embeds the author-supplied vector figure.

| Evidence | Files and use |
|---|---|
| Table I | [Classification rates](results/table1_classification.csv). Check each four-model macro-average against the appropriate clean or clean-correct denominator. |
| Table II | [Captioning scores and drops](results/table2_captioning.csv). Check aggregation and rounding from the reported target means. |
| Table III | [Semantic scores](results/table3_vqa_semantic.csv), [strict counts](results/table3_vqa_strict.csv). Check accuracy and drops using integer counts. |
| Table IV | [Paired ablation summaries](results/table4_ablation.csv). Recompute ASR, exact two-sided McNemar tests, and the six-comparison Holm adjustment. |
| Figure 3 | [Fidelity values](results/fig3_fidelity.csv). Replot the reported values for the 191 initially correct OpenCLIP images. |
| Sensor results | [Pooled counts](results/dsert_roll_pooled_counts.csv). Recompute the pooled point estimates. |
| Interval estimates | [Reported intervals](results/reported_intervals.csv). These are transcribed from the manuscript with the corresponding resampling unit. |

See the [evaluation protocol](docs/evaluation_protocol.md) for dataset and scoring details, and [additional results](docs/additional_results.md) for stability checks and scoring audits. The [geometry notes](docs/geometry_notes.md) expand the crop transformation and contrast interpretation. The [manifest](manifest.json) records the companion manuscript checksum, data provenance, and package file checksums.

## Scope and provenance

The paired-test audit recomputes McNemar and Holm values from the reported discordant-pair counts. Rebuilding those counts requires paired predictions for each image. Resampling the confidence intervals requires the corresponding per-image scores or per-sequence counts. The evaluation protocol identifies the source datasets and model versions.

## Citation

Use the [GitHub citation metadata](CITATION.cff) or the [BibTeX entry](CITATION.bib) to cite this evaluation supplement.

## License

The [MIT License](LICENSE) covers the original materials in this repository. The source projects provide the terms for their datasets and checkpoints.
