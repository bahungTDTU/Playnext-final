# Group 6 · Playnext final submission

**For the English Group 6 ZIP**, follow the [current setup and demonstration guide](releases/English/README.md). Run the commands below from the extracted `Source` folder. For older packages with scripts at the archive root, use the extracted root.

Read the English report at [TDTU/FIT PDF](output/reports/final-20261128/Playnext_Final_TDTU_FIT_EN.pdf) or [editable Word](output/reports/final-20261128/Playnext_Final_TDTU_FIT_EN.docx). Chapter 7 contains the product demonstration, business requirements and measured Discovery results. The package contains the serving models, catalog snapshots, built web interface and application source.

## Start on Windows

Install Python 3.11 with the Windows py launcher and start Docker Desktop with Linux containers. Extract the ZIP to a writable directory. From the extracted directory, run:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_submission.ps1
```

The first launch installs locked Python dependencies and obtains the PostgreSQL 17.5 image if necessary. It creates a local random database password, uses a separate Compose project and stores its database on port 55433. Visit [Playnext](http://127.0.0.1:8012/#recommendations). Select English in the language menu for the chapter 7 demo. On return visits run the same command. Press Ctrl+C to stop the web process. To stop this submission database, run `docker compose -p playnext-final-submission stop db`. For an existing empty PostgreSQL database, set DATABASE_URL and pass `-LocalPostgres` to the launcher.

The frontend build is included. To rebuild it from the included TypeScript source, use Node 22 and run `npm.cmd --prefix frontend ci` and `npm.cmd --prefix frontend run build`. The complete offline research archives and training data are inventoried in the academic report. The submission includes the payloads used for online recommendations and their pinned checksums.

## Chapter 7 demo

1. As a guest, open Distinctive mechanics and follow the editorial source for Put Out The Sun.
2. In the library mark Portal as a game you like, return to recommendations, filter Sports and compare Your picks with Outside your usual picks. Open Pool Nation, return and choose Show more.
3. Open Dying Light in the library. In a second terminal at the extracted root, use the commands below. Reopen the detail after publishing and after withdrawal. The dated snapshot gives 95% positive across 378,764 reviews. The default launcher uses the local .env in both terminals. When testing with a custom DATABASE_URL use the same connection in the second terminal.

```powershell
.venv/Scripts/python.exe -m scripts.import_discovery docs/testing/catalog-refresh/operator-demo.json --preview
.venv/Scripts/python.exe -m scripts.import_discovery docs/testing/catalog-refresh/operator-demo.json
.venv/Scripts/python.exe -m scripts.import_discovery docs/testing/catalog-refresh/operator-demo.json --withdraw
```

Discovery ranks the dated Steam snapshots in this package. The recent shelf uses the date of the visit. Check [Discovery evidence](docs/testing/catalog-refresh-20261213.md) for the December 2026 measurements. To open Research, register a local account. In the extracted directory, run `.venv/Scripts/python.exe -m backend.admin your-email@example.com` with that account’s email, then sign in again.
