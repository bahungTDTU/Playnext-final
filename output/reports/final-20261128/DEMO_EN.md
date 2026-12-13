# Playnext final presentation

15 minutes. Hùng and Long each have 7 minutes 30 seconds. The 90-second application demo is included in Long’s allocation. This slide sequence uses a 90-second Research example. Before class, sign in with a local administrator account, open Research and select the Expanded context. For the separate three-minute player and operator demonstration in Section 7.3, follow the [submission guide](../../../SUBMISSION.md).

| Time | Presenter | Slide | Subject |
|---|---|---:|---|
| 0:00–0:45 | Nguyễn Bá Hùng | 1 | Game recommendations with sparse user history |
| 0:45–2:10 | Nguyễn Bá Hùng | 2 | Data transformation in the Steam pipeline |
| 2:10–3:20 | Nguyễn Bá Hùng | 3 | How a review becomes a matrix entry |
| 3:20–4:40 | Nguyễn Bá Hùng | 4 | Most users have at most one positive game |
| 4:40–6:10 | Nguyễn Bá Hùng | 5 | A fair comparison uses the same hidden games |
| 6:10–7:30 | Nguyễn Bá Hùng | 6 | Popularity leads at one and three known games |
| 7:30–8:55 | Nguyễn Bảo Long | 7 | A Steam rule found by Apriori |
| 8:55–10:10 | Nguyễn Bảo Long | 8 | How often a rule actually fires |
| 10:10–11:40 | Nguyễn Bảo Long | 9 | K-means groups games with similar metadata |
| 11:40–12:55 | Nguyễn Bảo Long | 10 | Ranking accuracy and catalog coverage |
| 12:55–14:25 | Nguyễn Bảo Long | 11 | One recommendation in the local application |
| 14:25–15:00 | Nguyễn Bảo Long | 12 | What the Steam evidence supports |

### 1. Game recommendations with sparse user history

Nguyễn Bá Hùng · 0:00–0:45

Ask the audience to imagine giving a recommendation system only one Steam game. Our question is how well the next ten suggestions recover games that person also recommended. Across three user splits, popularity leads at one and three known games. At five, association rules with popularity backfill give the highest average, with uncertainty across users. Introduce Hùng and Long and the two studies.

### 2. Data transformation in the Steam pipeline

Nguyễn Bá Hùng · 0:45–2:10

Follow a review rather than reading the three totals as percentages. Expand each nested list of Steam reviews. Group repeated user–game pairs and discard conflicting labels. Keep positive pairs and join game metadata by app ID. There are 52,473 true review rows before grouping and joining. The output retains 47,492 distinct positive pairs for 2,869 games. Local Spark Parquet output matched the independent reference. Only after splitting users do we reach the 33,215 training cells shown here.

### 3. How a review becomes a matrix entry

Nguyễn Bá Hùng · 2:10–3:20

Use the handout aliases so the audience can trace one pair. The two reviews from T5 count only once when learning D’s popularity. A zero may mean the player has never seen the game, never reviewed it, or gave a review excluded by the positive policy. Keep this distinction when interpreting BPR’s sampled comparisons. For content features, the item field is also transformed. Tags and genres are encoded as TF-IDF weights or as a semantic embedding.

### 4. Most users have at most one positive game

Nguyễn Bá Hùng · 3:20–4:40

Read across all 25,485 users. The tallest bar is 13,104 people with one observed positive game. Another 2,358 have none. The 2–5 bin contains 8,658 users and the remaining 1,365 have six to ten. Someone with just one positive cannot supply both one known game and an independent answer. At seed 42, 99.924 percent of the training cells are empty. This sparsity makes a popularity baseline worth keeping and motivates reporting eligibility for every comparison.

### 5. A fair comparison uses the same hidden games

Nguyễn Bá Hùng · 4:40–6:10

Imagine six eligible positives A through F. Reserve A through E as the five-game support pool. Show A, then A–C, then A–E while keeping F as the same hidden answer. Candidate lists contain the train catalog minus the supplied games. Test users do not contribute to item factors. BPR estimates a new user vector using only support. Validation selected settings in 114 trials. Recall counts recovered answers. NDCG additionally rewards high placement. Both use a cutoff of ten.

### 6. Popularity leads at one and three known games

Nguyễn Bá Hùng · 6:10–7:30

Popular improves from 0.160090 to 0.177560 across support levels. BPR and the semantic hybrid both improve as they see more games, but remain below Popular. The full report also compares TF-IDF, ItemCF, blends and MMR. Association reaches 0.185439 at five. Ask whether that difference comes from a rule or a popularity fallback and hand over to Long at 7:30.

### 7. A Steam rule found by Apriori

Nguyễn Bảo Long · 7:30–8:55

Apriori builds from common games to common pairs and triples. If a subset is too rare, an itemset containing it cannot meet the count threshold. Here the antecedent is a two-game set and the consequent is Team Fortress 2. Support uses all baskets and equals 17/17,839, or 0.0953 percent. Confidence uses only the 34 baskets containing both antecedents. Lift compares that conditional frequency with the baseline frequency of Team Fortress 2. Such co-occurrence supports a suggestion, but does not identify a causal effect.

### 8. How often a rule actually fires

Nguyễn Bảo Long · 8:55–10:10

When a rule matches, use the rule for eligible games and fill the other positions with Popular. In seed 42 only three users triggered a rule and the average quality difference was zero. The other splits had more matches. Explain that we resampled paired users 2,000 times within each fixed split and fit. Every interval contains zero. The higher average is observed on these cases, but the evidence does not settle whether the method wins consistently.

### 9. K-means groups games with similar metadata

Nguyễn Bảo Long · 10:10–11:40

Distinguish this Course experiment from the full V1 ranking study. K-means starts from centers, assigns each vector to the nearest center and replaces each center by the average member vector. The within-cluster squared error decreases. We select k using sampled silhouette. At seed 42, scores are 0.0326, 0.0420 and 0.0485. The best grid setting still yields overlapping groups. Cluster 1 illustrates how tags and a representative game can describe the center, without claiming the cluster improves top-ten ranking.

### 10. Ranking accuracy and catalog coverage

Nguyễn Bảo Long · 11:40–12:55

Coverage is the fraction of games that appear at least once in any top-ten list. ItemCF reaches roughly a third of the catalog while Popular concentrates on a small group and has higher NDCG. For the short-history cohort, users have two to five observed positives. One known game leaves 1,239 / 1,280 / 1,195 eligible users by seed. For three the counts are 294 / 325 / 280. Changes in the means mix support length and cohort composition. No short-history user has a separate answer at five known games.

### 11. One recommendation in the local application

Nguyễn Bảo Long · 12:55–14:25

12:55–14:25. Use the pre-opened, signed-in tab. Spend up to 25 seconds showing the supplied game, up to 40 seconds showing an explanation, and the final 25 seconds connecting it to the model and returning to the deck. Explain any popularity fallback visible on screen. If the browser is unavailable, show the archived local screenshot in the same time slot.

### 12. What the Steam evidence supports

Nguyễn Bảo Long · 14:25–15:00

At 14:25 return to the research question. Popular led at one and three. Rule coverage and overlapping confidence intervals qualify the five-game result. Hosted CI passed on synthetic fixtures at ac410e1. The later launcher changes passed local checks. Thank the audience at 15:00.
