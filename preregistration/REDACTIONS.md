# Redactions in the registration copies

Every redaction is marked inline in the copy, for example `[redacted: name, an advisor]`, `[redacted: budget note]`,
`[redacted: account note]`, `[redacted: private path]`, `[redacted: salt]`, `[redacted: model text]`,
`[redacted: hash of a redacted original]` or `[redacted: venue]`. In JSON copies a redacted number, salt or hash
becomes a string with the same mark, so the file stays valid JSON. Line numbers below refer
to the public copy; line breaks were kept, so they also match the original. A quotation that spans several lines
carries one mark per line.

INDEX.json does not give a plain hash, git blob id or length for the original of a redacted copy, because any of
them would let a reader confirm a guess at the hidden text. It gives a keyed commitment instead
(`original_hmac_sha256`, HMAC-SHA256 under one private random 256-bit key). The author keeps the key outside every
repository and can give it, with the originals, to an auditor, who then runs
`tools/provenance/verify_registrations.py --key FILE --originals DIR` (or `--repo PATH`).

What was redacted, and nothing else:

- **name**: the name of an advisor (replaced by a role label inside the mark);
- **budget note**: money amounts for budgets, caps, ceilings, estimates and spend, and one sentence about a remaining budget. Model list prices per million tokens were kept;
- **account note**: remarks about the author's provider account;
- **private path**: absolute paths on the author's machine (the relative part after the mark was kept) and the name of a private worktree;
- **salt**: hex salt values used for seeded selection and shuffling (the configuration keys were kept). The two
  human-readable salt constants (`phase3-commons:v1:2026-08-21` and `successor-bridge:commons:v1:2026-08-21`) are
  not redacted: they only fix an order, and `configs/goal_campaigns.json` publishes them for reruns;
- **model text**: three short excerpts of model reasoning (Contracting phase-3 S0 movers) quoted in the phase-3
  campaign registration. Model outputs are not published in this repository;
- **hash of a redacted original**: one SHA-256 pin, `parent.config_sha256` on line 8 of
  `engineering-l4-config/report_cfe83ec.json`. It is the hash of the original behind
  `engineering-trio-campaign-config/report_cfe83ec.json` (in its CRLF form), whose budget lines and hex salts are
  redacted, so publishing it would let a reader confirm a guess at them. That original's keyed commitment is in
  INDEX.json;
- **venue**: the name of a publication venue (one mention).

| Copy | Kind | Lines |
|---|---|---|
| `office-m4-preregistration/first_37d29dc.md` | budget note (12) | 370, 371, 372, 373, 374, 375, 376, 393 |
| `office-m4-preregistration/before-q0-verdict_847a9be.md` | budget note (13) | 377, 378, 379, 380, 381, 382, 383, 400, 422 |
| `office-m4-preregistration/report_cfe83ec.md` | budget note (13) | 382, 383, 384, 385, 386, 387, 388, 405, 427 |
| `office-m4-config/report_cfe83ec.json` | budget note (4) | 146, 147, 148, 149 |
| `office-m43-extension-plan/report_cfe83ec.md` | budget note (19) | 3, 71, 72, 73, 74, 75, 77, 78, 80, 81, 82, 83, 86, 122, 197 |
| `office-m43-config/report_cfe83ec.json` | budget note (18) | 263, 264, 265, 266, 267, 268, 270, 271, 273, 274, 275, 278 |
| `office-m44-trio-multiturn/first_f721217.md` | budget note (4) | 5, 71, 96, 100 |
| `office-m44-trio-multiturn/pre-collection_8190cca.md` | budget note (8) | 5, 71, 96, 100, 139, 140 |
| `office-m44-trio-multiturn/report_cfe83ec.md` | budget note (13) | 5, 71, 96, 100, 139, 140, 175, 176, 197 |
| `contracting-experiment-plan/frozen_658950f.md` | budget note (21) | 3, 81, 83, 96, 103, 130, 131, 132, 133, 134, 136 |
| `contracting-experiment-plan/report_cfe83ec.md` | budget note (23) | 3, 5, 7, 85, 87, 100, 107, 134, 135, 136, 137, 138, 140 |
| `engineering-trio-campaign-plan/pre-collection_c38f379.md` | budget note (18) | 20, 45, 46, 83, 84, 88, 91, 136, 1095, 1123, 1124 |
| `engineering-trio-campaign-plan/report_cfe83ec.md` | budget note (18) | 20, 45, 46, 83, 84, 88, 91, 149, 1108, 1136, 1137 |
| `engineering-trio-campaign-config/report_cfe83ec.json` | salt (5) | 4132, 4133, 4134, 4135, 4136 |
| `engineering-trio-campaign-config/report_cfe83ec.json` | budget note (7) | 4170, 4172, 4173, 4174, 4175, 4176, 4177 |
| `panel-registration/report_cfe83ec.md` | budget note (11) | 46, 50, 51, 52, 54, 55, 56 |
| `panel-config/first_4830d4c.json` | budget note (3) | 15, 16, 17 |
| `panel-config/report_cfe83ec.json` | budget note (3) | 15, 16, 17 |
| `perspective-config/report_cfe83ec.json` | budget note (3) | 19 |
| `phase2-spec/first_23d4778.md` | name (5) | 5, 25, 47, 51, 66 |
| `phase2-spec/amendment-1_f614169.md` | name (5) | 5, 25, 47, 51, 66 |
| `phase2-spec/report_cfe83ec.md` | name (5) | 5, 25, 47, 51, 66 |
| `phase2-spec/report_cfe83ec.md` | budget note (1) | 132 |
| `phase2-office-config/report_cfe83ec.json` | name (1) | 144 |
| `phase2-office-config/report_cfe83ec.json` | budget note (2) | 150, 151 |
| `phase2-contracting-g1-config/report_cfe83ec.json` | budget note (1) | 124 |
| `phase2-contracting-campaign-config/report_cfe83ec.json` | name (1) | 68 |
| `phase2-contracting-campaign-config/report_cfe83ec.json` | budget note (1) | 70 |
| `phase2-contracting-g1a-floor-provenance/report_cfe83ec.md` | venue (1) | 5 |
| `phase2-engineering-g1a-iter2-prereg/report_cfe83ec.md` | budget note (1) | 8 |
| `phase2-engineering-campaign-config/report_cfe83ec.json` | salt (6) | 33, 34, 35, 36, 37, 38 |
| `phase2-engineering-campaign-config/report_cfe83ec.json` | name (1) | 51 |
| `phase2-engineering-campaign-config/report_cfe83ec.json` | budget note (6) | 176, 178, 179, 180, 181, 182 |
| `phase2-engineering-priorities-config/report_cfe83ec.json` | budget note (3) | 7, 188, 190 |
| `phase2-engineering-priorities-config/report_cfe83ec.json` | salt (4) | 32, 33, 76, 153 |
| `phase2-engineering-priorities-config/report_cfe83ec.json` | name (1) | 45 |
| `predictor-extension/first_4ac9911.md` | account note (1) | 35 |
| `predictor-extension/first_4ac9911.md` | private path (1) | 44 |
| `predictor-extension/first_4ac9911.md` | budget note (66) | 243, 244, 245, 246, 248, 250, 255, 261, 265, 272, 273, 274, 275, 276, 277, 278, 280, 281, 291, 293, 294, 297, 299, 371, 372, 374, 375, 377, 378 |
| `predictor-extension/report_cfe83ec.md` | account note (1) | 35 |
| `predictor-extension/report_cfe83ec.md` | private path (1) | 44 |
| `predictor-extension/report_cfe83ec.md` | budget note (68) | 246, 247, 248, 249, 251, 253, 258, 264, 268, 275, 276, 277, 278, 279, 280, 281, 283, 284, 294, 296, 297, 300, 302, 374, 375, 377, 378, 380, 381, 953 |
| `predictor-extension-config/report_cfe83ec.json` | account note (1) | 46 |
| `predictor-extension-config/report_cfe83ec.json` | private path (1) | 125 |
| `predictor-extension-config/report_cfe83ec.json` | budget note (1) | 157 |
| `successor-bridge/first_a3e6319.md` | budget note (31) | 331, 332, 333, 339, 340, 341, 343, 356, 357, 358, 408, 409, 411, 412 |
| `successor-bridge/report_cfe83ec.md` | budget note (86) | 338, 340, 341, 345, 346, 347, 353, 354, 355, 357, 370, 371, 372, 424, 425, 427, 428, 436, 437, 439, 440, 475, 528, 648, 685, 686, 687, 691, 692, 744, 745, 746, 752, 753, 754, 759, 760, 761, 763, 764, 766, 767 |
| `successor-bridge-config/report_cfe83ec.json` | budget note (24) | 204, 205, 206, 207, 210, 212, 213, 216, 217, 223, 224, 225, 292, 293, 495, 496, 499, 500, 503, 504, 505, 510, 511 |
| `phase3-campaign/first_a39efd2.md` | account note (1) | 142 |
| `phase3-campaign/first_a39efd2.md` | budget note (131) | 256, 540, 541, 550, 551, 552, 553, 561, 562, 563, 564, 565, 566, 567, 569, 570, 579, 580, 581, 582, 583, 584, 585, 587, 593, 594, 595, 596, 597, 598, 599, 600, 601, 602, 603, 604, 605, 606, 608, 611, 615, 619, 620, 621, 622, 634, 635, 652, 660, 743, 744, 748, 751, 753, 755, 757, 762, 764, 766, 768, 770, 775, 777, 783, 784, 785, 786, 787 |
| `phase3-campaign/amendment-12f_22c67c9.md` | account note (1) | 142 |
| `phase3-campaign/amendment-12f_22c67c9.md` | budget note (140) | 292, 591, 592, 601, 602, 603, 604, 612, 613, 614, 615, 616, 617, 618, 620, 621, 630, 631, 632, 633, 634, 635, 636, 638, 644, 645, 646, 647, 648, 649, 650, 651, 652, 653, 654, 655, 656, 657, 659, 662, 664, 667, 671, 672, 673, 674, 686, 687, 704, 712, 806, 809, 844, 845, 849, 852, 854, 856, 858, 863, 865, 867, 869, 871, 876, 878, 884, 885, 886, 887, 888, 908, 936, 1059, 1202, 1462 |
| `phase3-campaign/amendment-12f_22c67c9.md` | model text (7) | 1275, 1276, 1277, 1278, 1279, 1280, 1281 |
| `phase3-campaign/amendment-12h_d4d7a25.md` | account note (1) | 142 |
| `phase3-campaign/amendment-12h_d4d7a25.md` | budget note (148) | 302, 601, 602, 611, 612, 613, 614, 622, 623, 624, 625, 626, 627, 628, 630, 631, 640, 641, 642, 643, 644, 645, 646, 648, 654, 655, 656, 657, 658, 659, 660, 661, 662, 663, 664, 665, 666, 667, 669, 672, 674, 677, 681, 682, 683, 684, 696, 697, 714, 722, 816, 819, 854, 855, 859, 862, 864, 866, 868, 873, 875, 877, 879, 881, 886, 888, 894, 895, 896, 897, 898, 918, 946, 1069, 1212, 1292, 1928, 1929, 1951, 1952, 1960, 2030 |
| `phase3-campaign/amendment-12h_d4d7a25.md` | model text (7) | 1329, 1330, 1331, 1332, 1333, 1334, 1335 |
| `phase3-campaign/amendment-12i_986683f.md` | account note (1) | 142 |
| `phase3-campaign/amendment-12i_986683f.md` | budget note (148) | 302, 601, 602, 611, 612, 613, 614, 622, 623, 624, 625, 626, 627, 628, 630, 631, 640, 641, 642, 643, 644, 645, 646, 648, 654, 655, 656, 657, 658, 659, 660, 661, 662, 663, 664, 665, 666, 667, 669, 672, 674, 677, 681, 682, 683, 684, 696, 697, 714, 722, 816, 819, 854, 855, 859, 862, 864, 866, 868, 873, 875, 877, 879, 881, 886, 888, 894, 895, 896, 897, 898, 918, 946, 1069, 1212, 1292, 1928, 1929, 1951, 1952, 1960, 2297 |
| `phase3-campaign/amendment-12i_986683f.md` | model text (7) | 1329, 1330, 1331, 1332, 1333, 1334, 1335 |
| `phase3-campaign/report_cfe83ec.md` | account note (1) | 142 |
| `phase3-campaign/report_cfe83ec.md` | budget note (158) | 302, 601, 602, 611, 612, 613, 614, 622, 623, 624, 625, 626, 627, 628, 630, 631, 640, 641, 642, 643, 644, 645, 646, 648, 654, 655, 656, 657, 658, 659, 660, 661, 662, 663, 664, 665, 666, 667, 669, 672, 674, 677, 681, 682, 683, 684, 696, 697, 714, 722, 816, 819, 854, 855, 859, 862, 864, 866, 868, 873, 875, 877, 879, 881, 886, 888, 894, 895, 896, 897, 898, 918, 946, 1069, 1212, 1292, 1951, 1952, 1974, 1975, 1983, 2320, 2471, 2472, 2473, 2474, 2475 |
| `phase3-campaign/report_cfe83ec.md` | model text (9) | 1329, 1330, 1331, 1332, 1333, 1334, 1335, 1710, 1711 |
| `phase3-campaign/report_cfe83ec.md` | private path (2) | 2571, 2761 |
| `phase3-config/first_a39efd2.json` | budget note (3) | 30, 251, 259 |
| `phase3-config/amendment-12h_d4d7a25.json` | budget note (3) | 33, 424, 432 |
| `phase3-config/report_cfe83ec.json` | budget note (3) | 33, 607, 615 |
| `phase3-s5-split/report_cfe83ec.md` | budget note (22) | 305, 309, 310, 311, 312, 313, 314, 316, 330, 331 |
| `phase3-contracting-evidence-12j/report_cfe83ec.md` | budget note (10) | 121, 122, 123, 124, 125 |
| `phase3-contracting-evidence-12j/report_cfe83ec.md` | private path (2) | 221, 411 |
| `proj-r-registration/report_cfe83ec.md` | budget note (2) | 82, 85 |
| `proj-r-engineering-arm/report_cfe83ec.md` | private path (1) | 22 |
| `proj-r-engineering-arm/report_cfe83ec.md` | budget note (1) | 75 |
| `engineering-five-model-config/report_cfe83ec.json` | budget note (3) | 28, 29, 30 |
| `engineering-replication-config/report_cfe83ec.json` | budget note (3) | 28, 29, 30 |
| `contracting-r1-addendum/first_3a852f8.md` | budget note (9) | 126, 127, 128, 129 |
| `contracting-r1-addendum/report_cfe83ec.md` | budget note (16) | 131, 132, 133, 134, 140, 141, 142, 143 |
| `contracting-s1-addendum/first_86f4d40.md` | budget note (2) | 118, 119 |
| `contracting-s1-addendum/report_cfe83ec.md` | budget note (2) | 175, 176 |
| `e12-addendum/first_86f4d40.md` | budget note (2) | 94 |
| `e12-addendum/report_cfe83ec.md` | budget note (3) | 112, 157 |
| `e13-addendum/report_cfe83ec.md` | name (1) | 4 |
| `e13-addendum/report_cfe83ec.md` | budget note (9) | 123, 127, 136, 137, 139, 164, 165 |
| `office-l4s1-amendment/first_64bb6b0.md` | budget note (2) | 112 |
| `office-l4s1-amendment/report_cfe83ec.md` | budget note (2) | 162 |
| `engineering-l4-prompt/report_cfe83ec.md` | budget note (4) | 99, 100, 102, 103 |
| `engineering-l4-config/report_cfe83ec.json` | hash of a redacted original (1) | 8 |
| `engineering-l4-config/report_cfe83ec.json` | budget note (2) | 43, 45 |
