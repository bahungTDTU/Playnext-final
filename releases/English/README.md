# Playnext — Steam Game Recommendations

**Data Mining and Knowledge Discovery · Final project · Group 6 · Class 23K50201**

Nguyễn Bá Hùng (523K0006) and Nguyễn Bảo Long (523K0014)<br>
Faculty of Information Technology, Ton Duc Thang University

[Download the ZIP](Final_G6_523K0006_523K0014.zip) · [SHA-256](Final_G6_523K0006_523K0014.sha256) · [Verification](verification.json) · [Discovery ranking rules](#how-playnext-selects-and-ranks-games)

Playnext recommends games from a catalog of 2,741 titles. Guests can explore games without an account, select games they like and see why each recommendation appears. The Research section compares ranking methods on fixed datasets.

## 1. Run Playnext on Windows 10 or 11

### Requirements

- Install 64-bit Python 3.11 with the Python Launcher for Windows. Check the installation with `py -3.11 --version`.
- Start Docker Desktop in Linux container mode. Run `docker info` to check that the engine is ready.
- Leave ports `8012` (web and API) and `55433` (PostgreSQL) available.
- Connect to the internet for the first setup. The launcher downloads Python packages and the PostgreSQL 17.5 image. The web interface is already built. Game artwork and external sources also require internet access.

### Start the application

The Report folder in the ZIP contains Report.pdf, Report.docx and Presentation.pptx. Extract the entire ZIP to a writable folder such as `D:\Playnext`. Open PowerShell in the folder containing this README and run both commands.

```powershell
Set-Location .\Source
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\start_submission.ps1
```

Keep this window open. The first launch can take several minutes while the script creates a Python environment, starts the database, applies migrations and loads the catalog. When you see `Uvicorn running`, open **[Playnext](http://127.0.0.1:8012/#recommendations)**. Choose **English** in the language selector. The application remembers your choice in this browser.

The [Legacy readiness check](http://127.0.0.1:8012/api/ready?context=legacy) and [Expanded readiness check](http://127.0.0.1:8012/api/ready?context=f3) each return a status of `ready` when the corresponding models are available. If the web port is in use, append `-Port 8013` to the launch command and use port 8013 in the links above.

### Stop and restart

Press **Ctrl+C** in the server window. To stop PostgreSQL, run the following command from `Source`.

```powershell
docker compose -p playnext-final-submission stop db
```

Keep the generated `.env` file and its Docker volume together. To resume, start Docker Desktop and run the launch command again from the same `Source` folder.

## 2. Demonstrate Discovery

Sections 7.3–7.5 on PDF pages 32–34 cover the three-minute demonstration, business requirements and evaluation results. Start with a fresh guest session and use the English interface.

1. **Explore as a guest.** Open **For you → Distinctive mechanics**. Select *Put Out The Sun*, read the explanation of its gameplay and follow **Gameplay source**.
2. **Compare two lists.** Open **Discover**, search for *Portal* and click **Like** on the original game. Return to **For you**, select **Sports** under **Filter by genre** and leave **Sort by** on **Best match**. Compare **Your picks** with **Outside your usual picks**. In the supplied snapshot the first 12 games in each list have no titles in common. Open *Pool Nation*, use the browser’s Back and Forward buttons, then press **Esc**. Select **Show more games** to see all 19 outside picks.
3. **Update a catalog entry.** Find *Dying Light* in **Discover** and open its details. Keep the server running. Open a second PowerShell window in `Source` and run the following commands to preview and apply a one-game update.

```powershell
.venv\Scripts\python.exe -m scripts.import_discovery docs/testing/catalog-refresh/operator-demo.json --preview
.venv\Scripts\python.exe -m scripts.import_discovery docs/testing/catalog-refresh/operator-demo.json
```

Reload the page and reopen *Dying Light*. The Steam snapshot shows 95% positive feedback across 378,764 reviews. Withdraw the demo update with the command below, then reload the page to verify that the original record has returned.

```powershell
.venv\Scripts\python.exe -m scripts.import_discovery docs/testing/catalog-refresh/operator-demo.json --withdraw
```

The **New releases** list covers a rolling 90-day period. Its size can change after the date reported in Chapter 7.

## 3. Demonstrate Research

Slide 11 covers a separate 90-second demonstration of the Research section. Prepare the account before the presentation.

Register a local account in Playnext. From a second PowerShell window in `Source`, replace the example address below with the email address of that account. This command grants the account administrator access to the local application.

```powershell
.venv\Scripts\python.exe -m backend.admin your-email@example.com
```

Sign out and sign back in. Open **Research** and select **Expanded** to compare recommendations, or open the data mining lab to inspect the course experiments.

## 4. Inspect the implementation

All paths below are relative to `Source`.

| Directory | Contents |
|---|---|
| `frontend/src`, `frontend/dist` | React and TypeScript source code and the compiled web interface |
| `backend/app`, `backend/migrations` | FastAPI routes, Discovery ranking logic, model loading and PostgreSQL migrations |
| `ml`, `scripts` | Algorithms, preprocessing, training, evaluation and application commands |
| `configs`, `data/processed`, `submission-data` | Configuration, game metadata and release dates |
| `artifacts`, `experiments`, `output/final` | Trained models, parameters and aggregate results |
| `docs/product`, `docs/testing` | Ranking rules, results for eight Discovery profiles and the catalog demo batch |

Appendix A describes the full research workspace. This submission includes trained models and aggregate evidence for the demonstration. Repeating the training runs requires the original datasets, research environment and inputs specified for each experiment.

## 5. Run the tests or rebuild the web interface

After the initial setup, open PowerShell in `Source` and run the included tests.

```powershell
.venv\Scripts\python.exe -m pytest tests -q
```

To rebuild the web interface, install Node.js 22 and run the following commands from `Source`.

```powershell
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
```

---

# How Playnext selects and ranks games

[Back to the setup guide](#1-run-playnext-on-windows-10-or-11)

## What changes a recommendation?

**Filter by genre** keeps games whose metadata includes the selected genre. Every list excludes games the player has already liked or hidden. Guests can select **Like** on a card or find a title through **Discover**. Guest preferences apply to the current session. For signed-in players, PostgreSQL stores preferences and hidden games.

| Action | Effect |
|---|---|
| **Like** | Adds the game to the player's taste profile. |
| **Save** | Adds the game to the account's wishlist. |
| **Hide** | Removes the game from future recommendations. A saved copy stays on the wishlist. |

## Your picks

The **Sort by** menu changes how Playnext orders the filtered catalog. Steam App ID breaks ties in ascending order.

| Option | Ranking rule |
|---|---|
| **Best match** | Playnext compares a game's tags and genres with the player's liked games and preferred tags using cosine similarity. A feature shared by several liked games carries more weight. A quality adjustment adds up to 0.12 points. With an empty profile, the quality adjustment determines the order. |
| **New releases** | Playnext sorts all eligible games by release date, newest first. Games with missing or future dates appear last. |
| **Top rated** | Playnext ranks games by adjusted Steam rating. Games with fewer than 20 reviews or no published positive percentage appear after rated games. |

### How the rating works

Let `n` be the number of Steam reviews and `p` the published percentage of positive reviews on a scale from 0 to 100. Playnext adds the equivalent of 30 reviews at 50% positive to reduce the influence of small samples.

```text
adjusted rating = (n × p + 30 × 50) / (n + 30)
```

A game with 18 positive reviews out of 20 scores 66. A game with 850 out of 1,000 scores about 84. The second game ranks higher despite its lower raw percentage.

For **Best match** and **Outside your usual picks**, quality equals the adjusted rating divided by 100 when available. Otherwise, Playnext uses historical training popularity on a logarithmic scale, capped at 0.85. These signals come from different sources and have different scales.

## Other lists under For you

| List | Eligibility |
|---|---|
| **New releases** | The recorded release date falls within the last 90 days, including today. The separate **New to Playnext** badge can appear on an older game for the first 30 days after Playnext adds it to the catalog. |
| **Noteworthy** | The game has at least 20 reviews and an adjusted rating of at least 75 out of 100. The card shows the published positive percentage, review count and observation date. A single snapshot cannot establish a trend. |
| **Distinctive mechanics** | Guests can browse this list without choosing any games. Each entry has a reviewed description in English and Vietnamese, a Steam source and a verification date. |
| **Outside your usual picks** | Each game must have a familiar feature and introduce a new genre. The rules below explain how Playnext balances the two. |

## Outside your usual picks

### 1. Find a familiar feature

Playnext looks for a shared gameplay tag such as Physics, Puzzle or Crafting. If a player has chosen only tags, a specific preference such as Strategy can provide the connection.

Some games have sparse metadata. If a liked game has exactly one feature and that feature is its genre, Playnext can use Racing, Sports, Simulation, Strategy or RPG as the connection when there is no suitable gameplay tag. The card identifies the **Shared genre** and explains what makes the recommendation different.

### 2. Require a difference

The candidate must introduce at least one genre absent from the profile. Its Jaccard similarity to each liked game must be at most 0.50, using the combined set of tags and genres. Jaccard similarity divides the number of features in common by the number of distinct features across both games. Playnext excludes Indie, Early Access and Free to Play when identifying new genres and comparing genre combinations.

Games in a recognized series already represented by a liked game are ineligible. Each other recognized series may appear only once across all pages. When the source omits a franchise identifier, Playnext estimates the series from the title before a separator or installment number. This heuristic can group unrelated titles or miss related ones.

### 3. Rank and diversify the results

The initial score assigns 45% to quality, 35% to distance from the most similar liked game and up to 20% to shared gameplay features. Two shared features earn the full 20%.

- For the first 12 positions, Playnext prefers titles outside the first 12 **Best match** results under the same genre filter. Overlap remains possible when few alternatives qualify.
- With a genre filter, Playnext first favors the least frequently selected genre combination within the same priority group.
- Each previous appearance of the candidate's new genre reduces its score by 0.18. With a genre filter, Playnext also subtracts 0.35 times the mean Jaccard similarity between its genre set and those of the games already selected.
- **Show more games** continues the same order and keeps the current filter. A short or empty list is possible when few games meet the criteria.

## Catalog and research boundaries

A game with metadata can enter the candidate pool before any player interacts with it. Playnext filters out software categories and uses title patterns to exclude likely demos, downloadable content, soundtracks, season passes and add-ons from historical records. Some older records lack an official product type. For new batches, the operator checks the Steam page to confirm that each entry is a base game.

For example, [Put Out The Sun on Steam](https://store.steampowered.com/app/5575420/Put_Out_The_Sun/) combines ice mining and conveyor belts to extinguish a star. Its details include the source and the verification date of 12 December 2026.

The administrator's **Research** section uses fixed model versions, catalogs and experiment runs. Discovery builds the player's profile without using held-out queries or evaluation labels.

The ranking implementation is in [discovery.py](../../backend/app/discovery.py). The [before](../../docs/testing/sports-diversity/before.json) and [after](../../docs/testing/sports-diversity/after.json) results cover the same eight profiles.
