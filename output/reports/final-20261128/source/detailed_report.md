# 1. Research problem and study design
## 1.1 What can a system infer from one known game?
A player opens a catalog with thousands of games and selects Team Fortress 2 as a game they like. A useful recommendation system must turn that single observation into an ordered list. It can count how many other people recommended each game, look for players who selected similar games, or compare game descriptions. Each operation uses different evidence. Playnext investigates how much those choices matter as the player supplies one, three or five games.
The task is top-K retrieval. For each eligible user, the system assigns a score to each candidate game and returns the K highest. The experiment asks whether these lists recover historical recommendations that the algorithm could not see. The observed event is a positive Steam review. A purchase, an hour of play, a wishlist entry and a positive review each answer a different question. Only the last supplies the historical target used here. [1, P1]
## 1.2 Questions and evidence
!table Research questions and the observations that answer them
|Research question|Comparison or measurement|
|RQ1. How sparse is the evidence?|Count joined user–game pairs, empty histories, history lengths and empty matrix cells.|
|RQ2. How much does extra history help?|Compare ten rankers on the same users and hidden games at one, three and five known games.|
|RQ3. What do pattern mining and clustering reveal?|Measure when a rule fires, how it changes rankings and whether game metadata form compact clusters.|
|RQ4. Which trade-offs affect deployment?|Compare accuracy, catalog coverage and list diversity. Check whether the serving adapter reproduces offline rankings.|
## 1.3 Relationship to prior research
Item-based collaborative filtering estimates relationships from people who interacted with the same items [5]. Bayesian Personalized Ranking (BPR) learns from pairwise orderings [6]. Apriori discovers recurring combinations in transactions [8], while K-means groups points in a feature space [10]. These methods answer related but distinct questions. Playnext compares the rankings they support, then interprets the patterns and the clusters in their own units. The local web application makes selected results inspectable.
# 2. Data acquisition, transformation and exploration
## 2.1 Input files, fields and provenance
The UC San Diego repository provides several Steam releases. Group 6 used Version 1 review data and Version 2 item metadata, joined by Steam app ID. The input consists of two compressed historical snapshots. Reading the V1 review links and V2 metadata link from the source page reproduces this choice. The 1.3 GB V2 review collection is a separate source. The three publications requested by the dataset maintainers are credited in the bibliography [1–4].
!table Source inventory before transformation [P1]
|File and unit|Fields used|Recorded input|
|australian_user_reviews.json.gz · one raw user record|User key and nested reviews with game ID, Boolean recommendation and posted date|6,935,922 bytes. 25,799 user records.|
|steam_games.json.gz · one catalog record|Game ID, display title, tags and genres|2,740,516 bytes. 32,135 metadata records.|
The review side supplies the label. On the metadata side, genres and tags supply model features. The title makes an output readable. A description was absent from the surveyed metadata. Using review prose to create a candidate profile could reveal the held-out target, so the model reads only the agreed catalog fields. Source and intermediate manifests identify data by SHA-256 digest. A changed input requires a separately identified run. [P1, P2]
## 2.2 Observational unit and label policy
One reviewer may produce several records, and one record may describe several games. An observation is one review event after expanding this list. A pair is the unique combination of one person and one game. A positive pair means the retained Boolean recommendation is true. A positive history is the set of all such games for one person after the join. A zero in the binary matrix records an absence of retained positive evidence. It can refer to a game never encountered, a game played without review, or an excluded observation. This distinction motivates the training and evaluation rules in Chapters 4 and 5.
~ 2.3 Data Transformation from F1 to F3
F1 converts nested, imperfect source records into consistent relations. F2 converts those relations into trainable and measurable contexts. F3 converts the same training evidence into several mathematical representations. Changing the unit at any stage changes what can be counted. For example, the number of positive review rows exceeds the number of distinct usable positive pairs. [P1–P3]
!fig transformation|From source observations to the training matrix. The final stage shows seed 42 only. [P1, P2]
!table Transformation contract and its observable consequences
|Stage|Before → after|Rule and consequence|
|F1 · flatten and group|User with review list → one label set per user–game pair|Expand reviews, merge repeated user records and collapse duplicates. Remove a whole pair when true and false conflict.|
|F1 · join and persist|Positive pairs and source metadata → typed relations in Parquet|Keep the first valid metadata row for an ID. Keep users with zero joined positives. Leave incomplete dates without an invented year.|
|F2 · split and index|Typed relations → train catalog, sparse matrix and held-out cases|Split by user. Assign stable row/column indices. Save support, query and candidate descriptors separately.|
|F3 · fit and transform|Train catalog and matrix → vectors, rules and learned factors|Fit statistics from train. Freeze the selected settings before development-test. Convert only supplied games into a new user profile.|
Of 59,305 observations, 52,473 are positive and 6,832 are false. Across labels there are 874 surplus observations of repeated pairs and zero conflicting pairs. After deduplication there are 51,692 distinct positive pairs. A further 4,200 lack metadata, leaving 47,492 joined positives. The 874 count spans both labels, so subtracting it directly from positive rows alone gives the wrong answer. [P1]
~ 2.4 Exploratory data analysis
The full inventory has 25,485 users and 2,869 games with usable, joined positives. There are 2,358 users with zero retained games and 13,104 with exactly one. More than half the people therefore provide precisely one recorded recommendation. Splitting that single game into both input and answer would hand the system the answer. This is a property of the observed review histories, which may omit much of a player’s real activity. [P1, P2]
!fig history|Length of each user’s observed positive history after cleaning, aggregated across the full inventory. [P2]
## 2.5 What is concentrated in training?
In seed 42 the median training user has one positive and the 90th percentile has four. Among 2,434 training games, the median receives two positives, the 90th percentile receives 22 and the most frequent receives 2,503. A simple Popular ranker therefore has a strong signal before seeing any user profile. The long tail contains many candidates with too little co-occurrence to support confident neighbor or rule estimates. [P3]
The seed-42 matrix contains 33,215 ones among 17,839 × 2,434 = 43,420,126 possible cells. Its observed density is about 0.0765%, giving sparsity of 99.9235%. Compressed sparse row (CSR) storage records the column indices and values of observed entries and an array of row boundaries. The recorded CSR uses 469,940 bytes. An empty row is a known user whose two successive row boundaries are equal. [P2]
~ 2.6 Split-specific catalogs and missing metadata
!table Training context and common-cohort retention by random seed [P2]
|Seed|Train games|Train pairs|CSR bytes|Common validation users|Common test users|
|42|2,434|33,215|469,940|166|175|
|43|2,443|33,023|467,636|182|161|
|44|2,483|33,569|474,188|139|174|
Every split contains 17,839 training users, 3,822 validation users and 3,824 development-test users. Catalog size differs because a rare game may appear among training observations in one split and only among held-out people in another. All ten rankers in a split share its catalog. Comparing two models within that split is meaningful because they have the same possible answers.
In seed 42, 2,433 of 2,434 train games have tags and 2,362 have genres. Missing genres do not remove a game with valid tags from the collaborative or content comparison. A game with no informative features can receive little content evidence even if many people reviewed it. Popularity and metadata coverage should therefore be examined alongside vector-based scores. [P2]
## 2.7 Data quality checks and their limits
A reference cleaner and the local PySpark implementation agreed on eight groups covering users, games and metadata, interactions/labels/dates, quality counts, eligibility, history histogram, tag counts and genre counts. The F1 full-source restart repeated the comparison. F2 rebuilt the accepted contexts with 37 matching payload hashes. These checks test whether two paths produce the same records and splits. They cannot establish that Steam reviewers represent all players or that a missing review indicates lack of interest. [P1, P2]
The source contains 49,186 complete review dates and 10,119 incomplete dates. A random user holdout avoids silently assigning dates to incomplete records. It also changes what the experiment can establish. Here the question is recovery from partial historical preferences. A future-release or next-month prediction would require dated observations and a chronological evaluation.
# 3. Steam mini worked example
## 3.1 The input and the cleaning decisions
Steam mini follows one case throughout the report. The game names and app IDs are real. The seven user labels and their review observations form a constructed teaching example. T1–T5 supply the training baskets, V1 selects a setting and Q1 supplies the final hidden query. The split is deliberately small and explicit. Full V1 results appear separately in Chapter 6. [P7]
!table Steam mini game dictionary and input observations
|Code|Steam game or record|Meaning|
|A / B|440 · Team Fortress 2 / 550 · Left 4 Dead 2|A and B appear together for T1 and T2.|
|C / D|620 · Portal 2 / 4000 · Garry’s Mod|T1 recommends C. T5 recommends D twice.|
|E / X|570 · Dota 2 / 230410 · missing from mini metadata|E survives the join. X has no matching row in this miniature catalog.|
!table Before and after grouping, filtering and joining
|User|Raw observations in source order|Joined positive history|
|T1|A+, B+, C+, X+|{A, B, C}|
|T2|A+, B+|{A, B}|
|T3|B+, D+, E+|{B, D, E}|
|T4|D+, E+, B−|{D, E}|
|T5|D+, D+|{D}|
|V1 / Q1|V1: A+, C+ / Q1: A+, C+, E+|V1 {A, C} / Q1 {A, C, E}|
The sign denotes the Boolean recommendation. The 19 raw observations give 18 distinct user–game pairs after merging T5’s duplicate D. Keeping positive labels leaves 17, and excluding T1–X in the metadata join leaves 16. T4–B contributes no positive. If both true and false had appeared for that pair, the whole pair would be excluded by the conflict policy. [P1, P7]
~ 3.2 From clean pairs to a fitted model
!table F2 binary training matrix for Steam mini
|Training user|A|B|C|D|E|
|T1|1|1|1|0|0|
|T2|1|1|0|0|0|
|T3|0|1|0|1|1|
|T4|0|0|0|1|1|
|T5|0|0|0|1|0|
|Column total|2|3|1|3|2|
Training creates the popularity counts by summing each column. ItemCF also needs joint counts. For A and B, the ones overlap for T1 and T2. For A and C they overlap once. Their cosine similarities are 2/√(2 × 3) = 0.8165 and 1/√(2 × 1) = 0.7071. A has no overlap with D or E. The number of neighbors retained per source item determines whether C can receive a collaborative score from A.
## 3.3 Selecting the neighbor setting on V1
Give V1 only A. The held-out answer is C. With one retained neighbor, B receives a similarity score and the reported top three are B, D, E. There is no hit. With two retained neighbors, the displayed order is B, C, D. C now appears second. Recall@3 = 1 and NDCG@3 = 1/log₂(3) ≈ 0.63093, since the sole ideal hit would appear first. Select two neighbors using V1 and lock the choice. Ties follow the implementation’s stable game-ID order. [P7]
## 3.4 Scoring a new user
Q1 also supplies A, but the evaluation file hides C and E. A is removed from the candidate catalog. Popular orders D, B, E in the first three positions. ItemCF orders B, C, D. Popular retrieves E at rank 3, while ItemCF retrieves C at rank 2. Both capture one of two possible answers. The difference in placement will matter when the score discounts a later hit.
~ 3.5 Recall and NDCG by hand
!table Ranked lists for Q1, with binary relevance shown after each game
|Rank r|Discount 1/log₂(r + 1)|Popular|ItemCF|
|1|1.00000|D · 0|B · 0|
|2|0.63093|B · 0|C · 1|
|3|0.50000|E · 1|D · 0|
For each method, Recall@3 = |top 3 ∩ {C,E}| / 2 = 1/2. Discounted cumulative gain (DCG) multiplies each hit by the discount at its rank and sums. The ideal list puts C and E first in either order. Ideal DCG is 1 + 0.63093 = 1.63093. Normalized discounted cumulative gain (NDCG) divides the actual DCG by this common ideal. [11, P7]
!eq Popular:  DCG@3 = 0.50000      NDCG@3 = 0.50000 / 1.63093 = 0.30657
!eq ItemCF:  DCG@3 = 0.63093      NDCG@3 = 0.63093 / 1.63093 = 0.38685
This example explains why improving NDCG need not change recall. A player who reads only the top of the list encounters the retrieved game earlier in the ItemCF output. Both methods still miss one of the two hidden games. If the cutoff were reduced to two, Popular would have no hit, whereas ItemCF would retain C. In the full experiment all comparisons use a fixed cutoff of ten.
## 3.6 How the example maps to the experiment
A training row contributes to counts, model factors and rules. A validation row may choose a configuration. A development-test row may supply a specified support prefix to the already chosen algorithm. Its remaining games change only the evaluation score. Thus, if Q1’s hidden E had been added when counting A–E co-occurrences or choosing two neighbors, the final score would describe a different, leaked experiment. [P2, P3]
