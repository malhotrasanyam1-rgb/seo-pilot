# Using seo-pilot in the terminal

There are two ways. Pick one.

| | Path A: Claude Code in the terminal | Path B: the command line on its own |
|---|---|---|
| **What it is** | Claude (AI) runs the skills for you and explains everything | You run the Python commands yourself; no AI |
| **Best for** | Most people, beginners, anyone who wants advice and writing | Developers, automation, servers, quick checks |
| **You need** | A paid Claude plan (Pro, Max, Team, Enterprise) or a Claude Console account | Python 3.10+ and git |
| **You get** | Plain-language explanations, step-by-step plans, articles, fixes | The same Excel/Sheets reports and plans, without the explanations |

---

## Path A: Claude Code in the terminal (recommended)

### Step 1. Install Claude Code (2 minutes, once)
**Why:** seo-pilot is a plugin for Claude Code. **When:** only the first time.

Open a terminal (Mac: Terminal app. Windows: PowerShell. Linux: your terminal) and paste the line for your system:

| System | Command |
|---|---|
| Mac, Linux, Windows WSL | `curl -fsSL https://claude.ai/install.sh \| bash` |
| Windows PowerShell | `irm https://claude.ai/install.ps1 \| iex` |
| Windows CMD | `curl -fsSL https://claude.ai/install.cmd -o install.cmd && install.cmd && del install.cmd` |
| Mac with Homebrew | `brew install --cask claude-code` |
| Windows with WinGet | `winget install Anthropic.ClaudeCode` |

Close the terminal, open a new one, and check: `claude --version` (it prints a version number).
If it says "command not found", follow [Anthropic's install troubleshooting](https://code.claude.com/docs/en/troubleshoot-install.md).
Official instructions: [code.claude.com/docs/en/setup](https://code.claude.com/docs/en/setup).
On Windows, installing [Git for Windows](https://git-scm.com/downloads/win) is recommended.

### Step 2. Start Claude and log in (1 minute, once)
**Why:** Claude Code needs your Claude account.
```bash
mkdir my-seo && cd my-seo      # a folder for your reports (any name)
claude
```
The first time, a browser opens to log in. Then you see Claude's prompt.

### Step 3. Install the plugin (1 minute, once)
**Why:** this adds the 20 seo-pilot skills and commands. Type these inside Claude:
```
/plugin marketplace add malhotrasanyam1-rgb/seo-pilot
/plugin install seo-pilot@seo-pilot
```
Restart Claude (`/exit`, then `claude`) if the commands don't appear straight away.

### Step 4. Start the guide (5 minutes)
**Why:** it checks your site and tells you what to do first. **When:** now, then whenever you come back.
```
/seo-pilot:start
```
Give your website address. You get a site overview (how many pages, sitemap), a health score, the top fixes and a step-by-step plan saved in `reports/`.

### Step 5. Keep going
| Want to... | Type |
|---|---|
| see your next step | `/seo-pilot:next` |
| ask any SEO question | `/seo-pilot:ask why did my traffic drop?` |
| anything else | just say it, e.g. "audit my competitors", "write an article for drain cleaning cost" |

To use your real Google data, say "Set up seo-pilot" (see [Google setup](google-setup.md), section "On your own computer").

---

## Path B: the command line on its own (no AI)

### Step 1. Install the tools you need (once)
**Why:** the commands are written in Python and downloaded with git.
- **Python 3.10 or newer:** check with `python3 --version` (Windows: `py --version`). Get it from [python.org/downloads](https://www.python.org/downloads/) (Windows: tick "Add python.exe to PATH").
- **git:** check with `git --version`. Get it from [git-scm.com/downloads](https://git-scm.com/downloads).

### Step 2. Download seo-pilot (once)
```bash
git clone https://github.com/malhotrasanyam1-rgb/seo-pilot.git
cd seo-pilot
```
To update later: `git pull` inside the folder.

### Step 3. First run (2 minutes, once)
**Why:** the launcher creates its own private Python environment and installs what it needs. You don't need to do anything else.
```bash
scripts/seo-pilot --help          # Mac / Linux
scripts\seo-pilot.cmd --help      # Windows (CMD or PowerShell)
```
The first run takes a minute; later runs start straight away.

### Step 4. Check a website (no setup needed)
```bash
scripts/seo-pilot quickcheck mysite.com
```
**What you get** (in the `reports/` folder): `quick-check-<date>.xlsx` (Site overview, Action plan, Issues, Pages, Schema, AI readiness) and `action-plan.md` (numbered steps with why / do / don't).
Add `--max-pages 2000` to check more pages (default 150). Bigger sites take longer (roughly 1-2 minutes per 100 pages).
Mark steps done and see the next one: `scripts/seo-pilot progress --done "Write meta descriptions"`, then `scripts/seo-pilot progress`.

### Step 5. Connect Google for real data (15 minutes, once)
**Why:** reports, keywords, cannibalization, content refresh and alerts need Search Console / GA4.
1. Follow [Google setup](google-setup.md) to create the robot account and share Search Console, GA4 and a Sheet with it.
2. Put the key in your terminal session (never commit it):
   ```bash
   export GOOGLE_SERVICE_ACCOUNT_JSON="$(cat ~/Downloads/your-key.json)"          # Mac / Linux
   ```
   ```powershell
   $env:GOOGLE_SERVICE_ACCOUNT_JSON = Get-Content -Raw "$HOME\Downloads\your-key.json"   # Windows PowerShell
   ```
   To keep it for every new terminal, add the line to `~/.zshrc` or `~/.bashrc` (Mac/Linux), or use a password manager.
3. Create your site config: copy `config/example.config.json` to `seo-pilot.config.json`, fill in your details, then run
   `scripts/seo-pilot setup --profile seo-pilot.config.json` and `scripts/seo-pilot doctor` (everything should say ok).

### Step 6. The main commands
| Command | What it does | When |
|---|---|---|
| `quickcheck mysite.com` | site overview, audit and step-by-step plan, no setup | first, any time |
| `doctor` | checks your keys, config and Google access | after setup, when something fails |
| `report weekly` / `report monthly` | performance report vs previous period and last year | Mondays / the 1st |
| `audit` | full technical and on-page audit | every 1-3 months |
| `schema --url <page>` | schema score and corrected code | after the audit |
| `ai-search` | can AI assistants reach and cite you | every 1-3 months |
| `keywords` | groups your searches into topics | quarterly |
| `content-gap --competitor rival.com` | topics and questions you're missing | monthly |
| `competitors --competitor rival.com` | side-by-side competitor audit | quarterly |
| `topical` | topical map and coverage | quarterly |
| `cannibalization` | your pages competing with each other | monthly |
| `internal-links` | link suggestions for pages ranking 5-20 | monthly |
| `external-links` | outbound link audit, backlinks, outreach tracker | every 1-3 months |
| `refresh` | pages losing traffic | monthly |
| `abtest plan / start / analyze --name <test>` | SEO A/B test | when testing a change |
| `monitor` | weekly alerts | weekly |
| `guardrails --article a.md --brief b.json` | checks an article against every writing rule | before publishing |
| `feedback feature --title "..." --summary "..."` | link to request a feature | any time |

Put `scripts/seo-pilot` (Mac/Linux) or `scripts\seo-pilot.cmd` (Windows) in front of each command.
Every report is saved in `reports/` as Excel, and also written to your Google Sheet when `spreadsheet_id` is set.
