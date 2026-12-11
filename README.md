# LeetAbhyas

I kept solving LeetCode problems and forgetting them a month later. LeetAbhyas saves my accepted solutions in Git and emails me when they’re due for revision. *Abhyas* means practice in Hindi.

## Record an accepted solution

Submit your code normally on LeetCode. Once it’s accepted, from this checkout run (Python 3.10 or later, no packages required):

```sh
python3 record_solution.py two-sum ~/path/to/TwoSum.java
git add -- auto_sync_bot/submissions submissions_log.json
git commit -m "Record Two Sum solution"
git push
```

You can pass the problem URL instead of its slug. If you solved in the browser, copy just the solution code and use `pbpaste | python3 record_solution.py two-sum - --language java` on macOS. The script writes locally and never contacts LeetCode or pushes on your behalf. Review the files before you push: this repo is public.

Each solve is recorded in `submissions_log.json`. Repeating the same command for the same code on the same UTC date doesn't add a duplicate. Use `--replace` to update a named solution file; previous committed versions stay in Git. Existing archived files, including legacy exports with odd filenames, are preserved. To backfill a solve, pass `--date YYYY-MM-DD`; if you know its LeetCode submission ID, pass `--submission-id 123456789` to reuse an existing review entry instead of creating a second one.

## GitHub Actions

| Workflow | When | What it does |
| --- | --- | --- |
| Solved-count badge | Pushes to the log on main, daily at 6:30 AM IST, or manual | Counts unique logged problem slugs and renders `output/badge.svg` |
| Spaced-repetition reminder | Daily at 8:30 AM IST, or manual | Emails reviews due 7, 15, 30, 60 or 90 days after each logged solve |

![LeetAbhyas review email](assets/snapshot.png)

No LeetCode credentials or scheduled scraping are needed. A solve you don't record won't be picked up automatically, and old gaps won't be backfilled automatically.

For reminders, add `EMAIL_USER`, `EMAIL_APP_PASS` (a Gmail app password), and `TO_EMAIL` in **Settings → Secrets and variables → Actions**. For local email testing, you can set the same variables in a gitignored `.env` file. `python3 spaced_reminder.py --dry-run` previews today's reviews without sending email (requires `python-dotenv`).

By [Gaurav Sharma](https://github.com/alphaleporus), B.Tech Computer Engineering, BVCOE Pune.
