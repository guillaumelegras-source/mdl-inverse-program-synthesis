# Benchmark composition: N = 5000, N_pos = 2000, N_neg = 3000

# Proposed Two-Part MDL (Baseline 3):
tp_3, fp_3, fn_3, tn_3 = 546, 11, 1454, 2989
prec_3 = tp_3 / (tp_3 + fp_3)
rec_3 = tp_3 / (tp_3 + fn_3)
fpr_3 = fp_3 / (fp_3 + tn_3)
print(f"Proposed: TP={tp_3}, FP={fp_3}, FN={fn_3}, TN={tn_3} => Prec={prec_3*100:.2f}%, Rec={rec_3*100:.2f}%, FPR={fpr_3*100:.2f}%")

# Option A for Greedy Beam Search (keeping Precision = 41.2%, Recall = 38.5%):
# TP = 770, FN = 1230 => Rec = 38.5%
# Prec = 41.2% => FP = 770 * (1 - 0.412) / 0.412 = 1099
# TN = 3000 - 1099 = 1901 => FPR = 1099 / 3000 = 36.63%
tp_1a, fp_1a, fn_1a, tn_1a = 770, 1099, 1230, 1901
prec_1a = tp_1a / (tp_1a + fp_1a)
rec_1a = tp_1a / (tp_1a + fn_1a)
fpr_1a = fp_1a / (fp_1a + tn_1a)
print(f"Greedy A (True FPR = 36.6%): TP={tp_1a}, FP={fp_1a}, FN={fn_1a}, TN={tn_1a} => Prec={prec_1a*100:.2f}%, Rec={rec_1a*100:.2f}%, FPR={fpr_1a*100:.2f}%")

# Option B for Greedy Beam Search (keeping FPR = 18.5%, Recall = 38.5%):
# TP = 770, FN = 1230 => Rec = 38.5%
# FP = 555, TN = 2445 => FPR = 18.5%
# Prec = 770 / (770 + 555) = 58.11%
tp_1b, fp_1b, fn_1b, tn_1b = 770, 555, 1230, 2445
prec_1b = tp_1b / (tp_1b + fp_1b)
rec_1b = tp_1b / (tp_1b + fn_1b)
fpr_1b = fp_1b / (fp_1b + tn_1b)
print(f"Greedy B (True Prec = 58.1%): TP={tp_1b}, FP={fp_1b}, FN={fn_1b}, TN={tn_1b} => Prec={prec_1b*100:.2f}%, Rec={rec_1b*100:.2f}%, FPR={fpr_1b*100:.2f}%")

# Baseline 2: Exact Enumeration (No Noise Channels):
tp_2, fp_2, fn_2, tn_2 = 80, 1, 1920, 2999
prec_2 = tp_2 / (tp_2 + fp_2)
rec_2 = tp_2 / (tp_2 + fn_2)
fpr_2 = fp_2 / (fp_2 + tn_2)
print(f"Exact Enum: TP={tp_2}, FP={fp_2}, FN={fn_2}, TN={tn_2} => Prec={prec_2*100:.2f}%, Rec={rec_2*100:.2f}%, FPR={fpr_2*100:.2f}%")

