# Virginia State Bill Tracker

**[Open the tracker](https://va-bill-tracker.github.io)**

Search every bill in the Virginia General Assembly in plain English. See where it stands, who is behind it and how they voted. Free, nonpartisan and open source. Not a state website.

It is one web page and a folder of data files. There is no server, database, login or tracking.

## Put up your own copy

1. Create a public repository on GitHub named `virginia-bill-tracker`.
2. In the repository, open **Settings**, then **Pages**. Under **Source**, choose **GitHub Actions**.
3. Add these files to the `main` branch. Make sure the hidden `.github` folder goes too. With git:

   ```
   git init -b main
   git add .
   git commit -m "First version"
   git remote add origin https://github.com/YOUR-NAME/virginia-bill-tracker.git
   git push -u origin main
   ```

4. Open the **Actions** tab and wait for the green check mark. Your site is at `https://YOUR-NAME.github.io/virginia-bill-tracker/`. If you name the repository `YOUR-NAME.github.io`, the address is just that.

If you push before step 2, the first run fails. Do step 2, then press **Run workflow** on the Actions tab.

## How it stays current

`.github/workflows/site.yml` runs every hour. It downloads the state's files, checks them and republishes the site. GitHub sometimes runs scheduled jobs late. If a download fails, the live site keeps the last good data.

## Run it on your computer

```
python3 -m http.server
```

Then open http://localhost:8000. Opening `index.html` directly will not work, because browsers block it from loading the data files.

## What to update by hand

| File | What it holds | When to change it |
| --- | --- | --- |
| `data/roster.json` | Each legislator's party and district | After a resignation, special election or party change |
| `data/plain.json` | Plain-English explanations written by AI from the state's summaries | Optional. A bill without one shows the state's summary. If the state rewrites a summary, the old explanation stops showing. |
| `index.html` and `scripts/update.py` | The session code, `20271` | Each year. Next year is `20281`. |

Topics are sorted by words in each bill's title. The list is near the top of the script in `index.html`.

## Credits and licenses

- Bills, summaries, votes and legislators: [Virginia Legislative Information System](https://lis.virginia.gov/data-files). Please keep the credit and the links back to each bill's official page, as the state asks.
- Party and district: [Wikipedia](https://en.wikipedia.org/wiki/Virginia_General_Assembly). `data/roster.json` is shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- Everything else: MIT license. See `LICENSE`.
