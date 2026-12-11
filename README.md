# LeetAbhyas

I kept solving LeetCode problems and forgetting them a month later. LeetAbhyas fixes that with three GitHub Actions jobs. They pull my accepted submissions every morning, save the code and problem statement in this repo, and email me the problems that are due for revision.

*Abhyas* means practice in Hindi.

![How the jobs fit together](assets/automation-flow.svg)

## What runs, and when

| Workflow | Time (IST) | What it does |
| --- | --- | --- |
| `sync.yml` | 5:30 AM | Exports accepted solutions with [leetcode-export](https://github.com/NeverMendel/leetcode-export) into `auto_sync_bot/submissions/`, one folder per problem with the code and the problem statement, then updates `submissions_log.json` |
| `update_badge.yml` | 6:30 AM | Refreshes the log and renders a solved-count badge to the `output` branch |
| `spaced_repetition.yml` | 8:30 AM | Emails me every problem that is due for review today |

`track_submissions.py` asks LeetCode's GraphQL API for recent accepted submissions and merges them into `submissions_log.json` by submission id, so nothing already logged is lost. `spaced_reminder.py` reads that log and sends one HTML email through Gmail SMTP if anything is due.

## Review schedule

A problem comes back 7, 15, 30, 60 and 90 days after I solved it. On days with nothing due, no email goes out.

![A reminder email](assets/snapshot.png)

## Run it yourself

1. Fork the repo.
2. Under **Settings → Secrets and variables → Actions**, add:

   | Secret | Value |
   | --- | --- |
   | `LEETCODE_COOKIES` | Your full LeetCode cookie string (it must include `LEETCODE_SESSION` and `csrftoken`) |
   | `LEETCODE_USERNAME` | Your LeetCode username |
   | `EMAIL_USER` | The Gmail address that sends the reminders |
   | `EMAIL_APP_PASS` | A Gmail [app password](https://support.google.com/accounts/answer/185833), not your real password |
   | `TO_EMAIL` | Where the reminders go |

3. Enable Actions on the fork. Each workflow can also be started by hand from the Actions tab.

To run locally, put the same values in a `.env` file. It is gitignored, so it stays on your machine.

## Limits

- **The LeetCode cookie expires.** When it does, the sync stops quietly. That is why the log here ends in July 2026. Paste a fresh cookie into the secret and it picks up again.
- **The GraphQL query only returns recent submissions.** The daily run is what builds up the history. If the jobs stop for a while, older solves in that gap are not logged.
- **Reminders are per submission, not per problem.** If you solve a problem twice, it comes back twice. The log has 62 submissions across 46 problems.
- **Exported code files are named `{slug}.{ext}` literally.** The filename template in `sync.yml` is not being filled in. The code inside is correct.
- **The badge counts the wrong thing.** `update_readme_badge.py` counts files at the top of `submissions/`, not the problem folders, so it undercounts. It is left out of this README until that is fixed.

## Built with

Python, GitHub Actions, leetcode-export and Gmail SMTP. I solve in Java.

By [Gaurav Sharma](https://github.com/alphaleporus), B.Tech Computer Engineering, BVCOE Pune.
