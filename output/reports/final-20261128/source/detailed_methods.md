# 4. Mining methods and model training
## 4.1 Popularity, content and collaborative neighbors
Popular counts the number of distinct training users who recommended each game. Its scores are independent of the current profile, but exclusions still matter. Removing one or five supplied games changes which high-count games survive in the top ten. Popular also supplies a useful ordering when the system has insufficient information for a personalized score. [P3]
TF-IDF treats each game as a document of distinct tags and genres. A multiword tag remains a single token. Prefixing each token with its field prevents a genre and a tag of the same spelling from being silently merged. The term frequency counts presence in the game. Document frequency df(t) counts how many training games contain token t. A token seen almost everywhere supplies less information about which particular game matches a user. [12, P3]
!eq idf(t) = ln((1 + N) / (1 + df(t))) + 1
After multiplying term frequency by IDF, divide each game vector by its Euclidean length. With five game documents, a term appearing once has IDF ln(6/2) + 1 ≈ 2.099. A term present in all five has IDF 1. A user profile is the normalized sum of supported game vectors. Its dot product with a candidate’s unit vector equals their cosine. Contributions from individual tag dimensions can explain the score.
ItemCF uses a different kind of vector. Its coordinates are training users, and its entries indicate who recommended a game. Two games are similar when the same people recommend them. Playnext computes positive cosine neighbors, excludes self-links and keeps a selected number per source game. A candidate’s score is the sum of its retained similarities to supported games. The two-neighbor example in Chapter 3 shows why discarding a weak edge can remove an otherwise retrievable game. [5, P3]
~ 4.2 Bayesian Personalized Ranking
BPR learns vectors for users and games. The dot product of a user vector and a game vector gives a ranking score. A training triple (u, i, j) contains a user, a game i that user positively reviewed and a game j without an observed positive for that user. Training pushes i above j. The comparison can be noisy because a player could like an unreviewed game. [6, P3]
!eq z = pᵤ · (qᵢ − qⱼ)       σ(z) = 1 / (1 + exp(−z))
!eq J per triple = log σ(z) − (λ/2)(‖pᵤ‖² + ‖qᵢ‖² + ‖qⱼ‖²)
The first term rewards a positive margin. The second penalizes large factors. The implementation samples positive training pairs, samples unobserved catalog items for that user and accumulates minibatch gradients from a common snapshot. Its learning rate is 0.03 and batch size 256 in the selected run. Validation selects the factor dimension, regularization strength and number of epochs. Training-user vectors are discarded from the serving bundle.
## 4.3 One training update and one new user
Use the Steam mini triple (T1, B, D) with illustrative one-dimensional factors. Let p = 0.20, qB = 0.60 and qD = 0.10, learning rate 0.10 and λ = 0.01. The margin is 0.10, so the gradient multiplier g = σ(−0.10) ≈ 0.47502. The three updates use the original factors simultaneously.
!table One BPR ascent step on Steam mini [P7]
|Factor|Derivative before the update|New value|
|p|g(qB − qD) − λp ≈ 0.23551|0.22355|
|qB|gp − λqB ≈ 0.08900|0.60890|
|qD|−gp − λqD ≈ −0.09600|0.09040|
The new margin is about 0.11591. For a new Q1, initialize p at zero and keep all game vectors fixed. With qA = 0.50 and sample D as the comparison, one fold-in step produces 0.10 × 0.5 × (0.50 − 0.09040) = 0.02048. If qC = 0.40 and qE = 0.30, the resulting top three are B, C, E. These hand-set factors illustrate the update. The full model takes 40 support-only steps with 16 negatives per positive per step. The sampler cannot consult the hidden query.
~ 4.4 Semantic representations
A semantic encoder maps a sequence of tokens to numbers learned from language examples before this project. In Playnext, each input contains sorted, deduplicated tags and genres. The pinned English all-MiniLM-L6-v2 encoder produces token vectors. Masked mean pooling averages positions containing actual tokens, and length normalization gives a 384-dimensional vector per game. Local CPU inference uses the pinned tokenizer and ONNX model. The maximum input length is 256 tokens and the encoding batch size is 16. [7, P3]
!fig semantic|Encoding and ranking from game metadata. The saved vectors can be reused for different users.
With one support game A, the user profile is A’s unit vector. In a two-coordinate illustration let A = (0.8, 0.6) and B = (0.6, 0.8). Their dot product is 0.48 + 0.48 = 0.96. This is a measure of direction in the chosen space. Interpreting it as a 96% chance of a positive review would require a calibrated model and a different experiment.
!table Same four candidates, illustrative coordinates and saved seed-42 embeddings [P7]
|Candidate|Illustrative vector|Toy cosine with A|Measured 384-D cosine with A|
|B · Left 4 Dead 2|(0.6, 0.8)|0.96|0.865994|
|C · Portal 2|(1, 0)|0.80|0.913087|
|D · Garry’s Mod|(0, 1)|0.60|0.901686|
|E · Dota 2|(0.8, −0.6)|0.28|0.895680|
The miniature scores rank B, C, D first. The stored representation ranks C, D, E first within these four candidates. In both cases the arithmetic is cosine. A different representation changes which games are close together. The 384-dimensional column uses the same app IDs and actual saved vectors, while the two-dimensional illustration makes every multiplication readable.
~ 4.5 Hybrid scores and diversity reranking
A hybrid lets content evidence contribute alongside BPR. A cosine similarity and a latent-factor dot product can have different ranges. Playnext rescales each score branch over the eligible candidates before mixing. Given a branch minimum m and maximum M, let s′ = (s − m)/(M − m). A constant branch maps to zero. Because this transformation depends only on the candidate scores, it can be performed before the hidden outcomes are revealed. [P3]
!eq fixed(i) = α × content′(i) + (1 − α) × BPR′(i)
!eq adaptive(i) uses α = a / (a + number of known support games)
For example, suppose B has normalized content/BPR scores (1.0, 0.2) and C has (0.1, 0.8). At α = 0.25 their mixed scores are 0.40 and 0.625. C ranks first. With a = 0.5, the adaptive content weight falls from 1/3 with one support game to 1/11 with five. This schedule expresses a modeling assumption that collaborative factors become more informative as support grows. The scores in Chapter 6 test its practical consequences.
Semantic hybrid uses the same candidate-level normalization, with a semantic score in the content position. A selected α of zero is an informative validation result. It gives that branch no influence in the selected configuration. Differences between two selected hybrids may reflect both their representation and their independently selected weights.
## 4.6 Maximal Marginal Relevance
MMR constructs a list one position at a time from a shortlist of high-relevance candidates. At each step it trades the candidate’s base relevance against its greatest similarity to an item already selected. A relevance-only ranking can fill several positions with nearly identical games. A redundancy penalty can reserve some of those positions for different metadata profiles. [9, P3]
!eq utility(i) = λ × relevance(i) − (1 − λ) × max similarity(i, selected)
The first choice has zero redundancy penalty. The implementation uses a 50-item pool under the recorded top-ten protocol. For λ = 1 the base order survives; smaller values allow a lower-relevance candidate to move up. Returned scores retain base relevance, so the ordering also depends on the state of the partial list. In the accepted F3 selection, λ = 0.75 only in seed 42. The two other splits selected 1.
~ 4.7 Apriori and association rules
A transaction is one training user’s set of distinct positively reviewed games. An itemset is a combination of games within a basket. Its count is the number of baskets containing every member. Apriori uses the fact that a superset can occur no more often than any subset. If C occurs only once, a pair containing C cannot meet a minimum count of two. Removing C at the singleton stage avoids testing all larger combinations containing C. [8, P3]
!fig apriori|Steam mini rule discovery. The arrows show how training baskets become a recommendation for Q1.
For Steam mini, counts of A through E are 2, 3, 1, 3 and 2. With minimum count 2, the frequent singletons are A, B, D and E. The candidate pair counts are AB = 2, AD = 0, AE = 0, BD = 1, BE = 1 and DE = 2. Only AB and DE survive. Neither provides a common prefix with the other for a three-item candidate.
!table From frequent pairs to directed rules, with minimum confidence 0.5
|Rule|Support · joint baskets / 5|Confidence · joint / antecedent|Lift|
|A → B|2/5|2/2 = 1|1 / (3/5) = 5/3|
|B → A|2/5|2/3| (2/3) / (2/5) = 5/3|
|D → E|2/5|2/3| (2/3) / (2/5) = 5/3|
|E → D|2/5|2/2 = 1|1 / (3/5) = 5/3|
Given A, only A → B fires. Its weight is confidence × log₂(lift) ≈ 0.73697. Popular fills the remaining slots with D and E, giving B, D, E. Rule support here is the fraction of all baskets containing both sides. User support is the set supplied by one player. Keeping the two meanings distinct is essential when reporting rule applicability.
~ 4.8 K-means and exploratory clustering
K-means partitions game vectors into k clusters. A centroid is the arithmetic mean of the vectors assigned to a cluster. Lloyd’s algorithm alternates two operations. Assign each point to its closest centroid by Euclidean distance, then recalculate the centroid of each cluster. The objective is the within-cluster sum of squared errors (SSE). It measures how far each point lies from its assigned center. [10, P4]
!eq SSE = sum over games i of ‖xᵢ − centroid assigned to i‖²
In Steam mini, use two binary features in order, Free to Play and Puzzle. A and E are at (1,0), B and D at (0,0), and C at (0,1). Zero coordinates mean both selected tags are absent. Other metadata for B and D still exist. Start with centers at A and C. Break ties in favor of cluster 1 for this worked calculation.
!fig kmeans|One Lloyd iteration on the five games. The printed multiplicities show overlapping points.
The first assignment places A, B, D and E in cluster 1 and C in cluster 2. The first center moves to ((1+0+0+1)/4, 0) = (0.5, 0). Initial SSE is 2 because B and D each contribute 1. Updated SSE is 4 × 0.5² = 1. C contributes zero. The next assignment leaves all five games in their current clusters.
The Course study uses normalized TF-IDF in all available tag and genre dimensions and excludes empty feature rows. Centroids are ordinary arithmetic means and are not rescaled after an update. Ten initializations, the current split seed and a declared k grid define the fitted model. Cluster IDs name groups within one run; the numeric labels across runs can permute. Chapter 6 reports silhouette and initialization stability for the real catalog. [P4]
# 5. Evaluation protocol and uncertainty
## 5.1 Building a comparable test
The random seeds 42, 43 and 44 define three user-disjoint 70/15/15 splits. Within each split the encoder weights are pretrained, while vocabulary, IDF, popularity, co-occurrences, rules and BPR item factors depend only on the training context. The validation users select settings. Before development-test scoring, the project stores the settings and a single lock covering all three seeds. A test result cannot then influence which epochs or thresholds are recorded as selected. [P2, P3]
!fig protocol|One common-cohort user. Nested support sizes share a fixed hidden query and one train catalog. [P2]
A common-cohort user starts with at least six positives. Five form a reserved pool in a deterministic order. Only the first one, three or five are revealed. The query is the rest of the original history after intersecting it with the train catalog. The user is eligible when all five reserved games are in that catalog and at least one query game survives. Unused pool games remain possible candidates because only the supplied prefix is excluded. They receive no relevance credit. This keeps the same hidden answer across support levels.
For seed 42, 219 test users passed the initial history threshold. Of these, 41 lost eligibility through an out-of-catalog support and three more had an empty query, leaving 175. Analogous post-filter totals are 161 and 174 for seeds 43 and 44. These are substantially smaller than the 3,824 assigned test users in each split. The reported mean therefore describes the eligible population.
~ 5.2 Metrics, competing goals and uncertainty
!table What each metric measures and what its denominator counts
|Metric|Computation|Interpretation|
|Recall@10|Number of distinct query hits in first ten / query size|Share of this user’s known hidden answers retrieved.|
|NDCG@10|Sum of hit discounts / best possible such sum|Rewards earlier hits. The ideal has min(10, query size) hits.|
|Catalog coverage|Distinct recommended games for the cohort / train catalog size|Reach across people. A highly repeated list has low coverage.|
|Intra-list diversity (ILD)|Mean pairwise 1 − cosine of games with usable TF-IDF vectors within a list|Dissimilarity within a person’s list. Users with fewer than two usable vectors are excluded from ILD.|
|Popularity of exposure|Training popularity of recommended items, averaged over outputs|Describes concentration in well-observed games.|
The study first averages per-user ranking scores within a split, then takes the unweighted mean of the three split means. The sample standard deviation measures variation among the three means. At support one and three the separate short-observed cohort targets people with two to five or four to five recorded games, respectively. The two estimates use different people. At support five, this cohort has no eligible case. The reported empty cells remain unscored. [P2, P3, 11]
A conditional paired bootstrap serves a different purpose. For a fixed fitted split, compute a score difference between the same two methods on each user. Sample users with replacement, keeping both scores of each sampled user together. Repeat 2,000 times and read the 2.5th and 97.5th percentiles of the mean differences. These intervals condition on the fitted models and selected people. There is no refit, cross-seed pool or multiplicity adjustment. A zero inside an interval leaves the sign of the advantage unresolved.
With zero known games the historical protocol uses a separate fallback contract. Explicit onboarding preferences may help the live application, but deriving them from test answers would reveal the answer to the model. Random historical splits measure development performance. They do not estimate satisfaction in a future online experiment. [P2, P3, P5]
