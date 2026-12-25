# IJEPES-D-26-05787 | Revision figures

Open IJEPES_Figure_Review_Final.pdf for the ten figures with captions. Use the separate vector PDFs in LaTeX. PNGs are 300 dpi. Figure_commands.tex assumes graphicx, full-width floats and supplementary figures at the end. Insert main floats near their first citations. The supplied commands reset numbering for S1 and S2.

From the extracted Final folder, install numpy, pandas, scipy, matplotlib and pymupdf. Run python model.py, python plots.py and python assemble.py in that order. All inputs for these three commands are in data/. This folder contains figure data. The sibling directories contain the simulator modifications and recorded runs. The optional recount.py uses separate raw archives via relative paths to reconstruct data/recount.csv. It is unnecessary for plotting.

Figure 1 extends the submitted diagram. Figures 2, 3 and 8 compare the original and monitoring experiments with separate labels. The original packet experiment used 60 stations. The core monitoring experiment used 32. Monitoring order groups both contain both disturbances. Neither order group is a replication of the original workload. S1 and S2 preserve the original delivery evidence.

In Figures 2 and 8 the colors distinguish exchange arms. In scheduler comparisons, policy_colors.json fixes each configuration's color. RR means credit-based round robin, BSR means buffer status report and RA counts random-access resource units. A uses reports from the selected exchange, W retains the exchange and suppresses those updates, and N omits the selected exchange. Other reporting remains possible under N.

For Figure 5 the matched configuration contrasts appear in data/between_rules.csv. Buffer-aware polling is an adaptation for one access category. Figure 7 is descriptive. Figure 8 uses the share of each entire accounting window. Gross equals overlap plus exclusive. Exclusive time is not a prediction of the time saved by omitting an exchange.
