# Task 3: Server Configuration as Code

> **For your certificate you only need the steps in START-HERE.md.** This file describes the full version. It is optional.

**Field:** DevOps · **Level:** Applied · **Time:** about 19 hours

**Organisation:** Kathavan Audio Pvt Ltd (fictional), Bhubaneswar, Odisha

## The situation

Kathavan Audio Pvt Ltd (fictional) runs its audio app on 14 Linux servers: four API servers, five transcoders that convert uploaded audio, two web servers, a feed-sync server, an SSH jump host (bastion) and one old server that will be switched off on 31 January 2027.

For three years, people have set these servers up by hand. There is a written standard (`BASELINE.md`), and an informal log of hand changes (`OPS-NOTES.md`). But not everyone writes in the log, and nobody has checked the servers against the standard for months. Some differences are on purpose. Some are forgotten experiments. Some are security holes.

The platform lead ran a collector script on every server on 9 December. You have the snapshots. Your job is to describe how every server **should** be, as code, so that a tool can show exactly what has drifted, and then to plan the clean-up safely. You will not touch any real server. The `apply` command in this kit only simulates the change on the snapshot files.

## What is in this kit

| Path | What it is |
| --- | --- |
| `snapshots/<host>/` | One folder per server (14). Each has `facts.json` (OS, vCPUs, memory, IP, time zone, clock offset, console tags), `packages.txt`, `services.txt`, `users.txt`, `sshd_config`, `sysctl.conf`, `crontabs.txt`, `ports.txt`, and where relevant `env/*.env` (secrets shown as `<redacted>`) and `files/` (nginx sites and systemd units). |
| `BASELINE.md` | The written standard, version 3: what every server must have, what each role adds, the allowed differences and the special rules for legacy-01. |
| `OPS-NOTES.md` | The team's log of hand changes from August to December 2026. Some changes were approved for every server, some were meant to be temporary. |
| `DESIRED-STATE-FORMAT.md` | How to write the desired state: inventory, groups, host files, sections, merge order, templates and variables. **Read this before you start writing JSON.** |
| `tools/drift.py` | The drift tool. `matrix` shows each setting across all hosts, `compare` diffs two hosts, `validate` checks your files, `plan` lists the changes, `apply` simulates them. Standard library only. |
| `desired-starter/` | A starting desired state: an inventory with every host in group `all` only, and a nearly empty `group_vars/all.json`. |
| `DRIFT-REGISTER.template.csv` | The header row for your drift register. |
| `collect.sh` | How the snapshots were collected. For reference only. Do not run it. |

You need Python 3.9 or newer, Git, a text editor and a free GitHub account. No servers, cloud account or paid tools. In Windows PowerShell 5, `>` saves files as UTF-16, which GitHub shows badly: use `| Out-File -Encoding utf8 <file>` instead of `> <file>` when you save tool output.

## Steps

1. **Set up.** Create a public GitHub repository, for example `kathavan-config`. Copy into it: `snapshots/`, `tools/`, `BASELINE.md`, `OPS-NOTES.md`, `DESIRED-STATE-FORMAT.md`, and `desired-starter/` renamed to `desired/`. Copy `DRIFT-REGISTER.template.csv` as `DRIFT-REGISTER.csv`. Add `converged/` to `.gitignore`. Commit.
2. **Explore before you write.** Read `BASELINE.md` and `OPS-NOTES.md`. Then run `python tools/drift.py matrix --snapshots snapshots --section <name>` for every section (`timezone`, `packages`, `services`, `users`, `sshd`, `sysctl`, `cron`, `env`, `files`, `facts`). Use `compare` on servers that should be alike (for example `web-01` and `web-02`). Write every difference you find into `DRIFT-REGISTER.csv` as you go.
3. **Decide what each server really is.** The console tags in `facts.json` were typed by people. Check them against what is installed and running. Put every host into the right groups in `desired/inventory.json`. You will need groups for the baseline, for the Ubuntu release, for each role and for the legacy server.
4. **Write the group files** in `desired/group_vars/` from `BASELINE.md`, and the approved changes from `OPS-NOTES.md`. Remove what must go: accounts of people who have left, forbidden packages, a second web server, temporary experiments.
5. **Write the templates** in `desired/templates/`: the api nginx site and api unit file (their text is in `BASELINE.md`), the transcoder unit (as on tx-01, with `MemoryMax` as a variable) and the web nginx site (the approved version: find out from `OPS-NOTES.md` which server has it). When your templates are right, `plan` shows **no** file change on a server whose file has not drifted.
6. **Generate the sizing values.** Write `scripts/gen_host_vars.py`. It reads `snapshots/*/facts.json` and writes `desired/host_vars/<host>.json` with the sizing values from `BASELINE.md` (`WEB_CONCURRENCY`, `DB_POOL_SIZE`, `TX_WORKERS`, `MemoryMax`) for the servers that need them. Do not type these numbers by hand.
7. **Plan until the plan is right.** Run `validate` until it prints `VALID`. Then run `plan`. Every change in the plan must match a register row with decision `fix`. Nothing with decision `keep` or `ask-owner` may appear in the plan. Save the final plan twice: `python tools/drift.py plan --desired desired --snapshots snapshots > plan.txt` and the same with `--format json > plan.json`.
8. **Prove it converges.** Run `apply --out converged`, then `plan` against `converged`. It must show 0 changes. Save that output as `plan-after.txt`.
9. **Finish the register.** `DRIFT-REGISTER.csv` needs one row per difference, using the template's columns. `class` is one of `security`, `accidental`, `approved-change`, `allowed-difference`, `inventory` or `unknown`. `decision` is `fix`, `keep` or `ask-owner`. `evidence` points to a `BASELINE.md` section, an `OPS-NOTES.md` date or a snapshot file. Add a row for each wrong console tag (section `inventory`).
10. **Write `REMEDIATION-PLAN.md`.** Group the fixes into waves. Security items come first. For each wave, list the register ids, the hosts in order (one host per role first, as a canary), what you will check after each change, and how to undo it. End with "Questions for the platform lead" (your `ask-owner` rows) and "Console tags to correct".
11. **Write `README.md`** for your repository: what is in it, the exact commands to reproduce `plan.txt`, the plan's summary line, and your five most important decisions with one sentence of reasoning each.

## Deliverables

One public GitHub repository link. The repository must contain:

- `desired/` with `inventory.json`, `group_vars/`, `host_vars/` and `templates/`;
- `scripts/gen_host_vars.py`;
- `plan.txt`, `plan.json` and `plan-after.txt`;
- `DRIFT-REGISTER.csv` and `REMEDIATION-PLAN.md`;
- `README.md`, plus the `snapshots/` and `tools/` folders from the kit so anyone can rerun your plan.

## How to submit

Make sure the repository is **public**. Open it in a private browser window to check. Paste the repository link (for example `https://github.com/your-name/kathavan-config`) into the Task 3 box on your Torodo dashboard. Do not upload files anywhere else. A person reviews every submission within 24 hours.

## Acceptance criteria

Your submission is accepted when all of these are true:

1. The repository is public and has every item listed under Deliverables. Running `python tools/drift.py validate --desired desired --snapshots snapshots` prints `VALID`.
2. `inventory.json` puts every server in the group of the job it really does, including the two servers whose console tags are wrong, and the legacy server has its own group.
3. The plan contains every security fix and every accidental drift that the baseline and the ops notes call for. The reviewer reruns `plan` and compares it with the answer key.
4. The plan changes none of the allowed differences (sizing values, the bastion's forwarding setting, legacy-01's time zone, app settings, files and packages, the feed jobs on the feed server), and it changes files only on the three servers whose files have drifted.
5. `plan-after.txt` shows `Plan: 0 to add, 0 to change, 0 to remove`.
6. `DRIFT-REGISTER.csv` has a row, with class, decision and evidence, for every change in the plan, for each allowed difference, for each wrong console tag, and for the unclear settings, which are marked `ask-owner`.
7. Running `scripts/gen_host_vars.py` reproduces the committed `host_vars` files, and `REMEDIATION-PLAN.md` puts security first, uses a canary host per role, and gives a check and an undo step for each wave.

## Before you submit, check yourself

- Which console tags did you not trust? What did you look at to decide?
- On web-02, which value of `PasswordAuthentication` does sshd actually use? Why?
- Does your plan change anything on legacy-01 apart from security items?
- Which settings did you mark `ask-owner` instead of deleting? What could break if you were wrong?
- A new 8-vCPU api server, api-05, arrives tomorrow. What would you change in your repository? (Ideally: one inventory line, then run your script.)
- Could someone make the plan "clean" by copying the current values into the desired state? How does your register show you did not do that?

Data notice: all data is synthetic and created for Torodo. Kathavan Audio, its servers, people, IP addresses, host names and package versions in this kit are fictional or illustrative.
#   t o r o d o - s e r v e r - c o n f i g u r a t i o n - a s - c o d e  
 