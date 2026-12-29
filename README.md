# Task 3: Server Configuration as Code

**Field:** DevOps  
**Organisation:** Kathavan Audio Pvt Ltd (Fictional)  
**Task:** Server Configuration as Code

## Project Overview

This project checks Linux server configurations against an approved security and configuration baseline.

The objective is to identify configuration drift, highlight security weaknesses, document differences, and propose safe repairs.

The project uses the provided server snapshots. No production servers were accessed or modified.

## Servers Analysed

The checker analyses three server snapshots:

- `api-01`
- `api-02`
- `web-01`

It evaluates ten configuration categories for each server.

## Configuration Checks

The Python checker validates:

1. Time zone
2. Required package versions
3. Forbidden packages
4. Required running services
5. SSH security settings
6. Kernel settings
7. Authorized accounts
8. User IDs (UIDs)
9. Groups
10. Login shells

## Repository Structure

```text
torodo-server-configuration-as-code/
│
├── snapshots/
│   ├── api-01/
│   ├── api-02/
│   └── web-01/
│
├── tools/
│   ├── check_baseline.py
│   └── results.txt
│
├── BASELINE.md
├── OPS-NOTES.md
├── DIFFERENCES.md
├── REPAIRS.md
├── EXPLANATION.md
├── START-HERE.md
└── README.md
```

The repository also retains the original project resources and other supplied snapshots.

## Tools and Technologies

- Python 3
- Linux configuration files
- SSH and systemd configuration
- Sysctl kernel parameters
- Windows PowerShell
- Git and GitHub

No additional Python packages are required by the checker.

## How to Run the Checker

**Requirements:**
- Python 3.9 or newer
- Git
- Windows PowerShell, Linux terminal, or another supported command-line environment

Run the following command from the repository root:

```bash
python tools/check_baseline.py
```

To execute the checker and save its output:

```powershell
python .\tools\check_baseline.py | Tee-Object .\tools\results.txt
```

## Results

The checker evaluates 30 configuration checks across three servers.

| Result | Count |
|---|---:|
| OK | 26 |
| DIFFERENT categories | 4 |
| Total checks | 30 |

The four categories containing differences represent five individual deviations.

### Identified Differences

**api-01**
- `X11Forwarding` is enabled but should be disabled.
- `MaxAuthTries` is 6 instead of the required 3.
- The unauthorized `sanjib` account exists.

**api-02**
- The unauthorized `sanjib` account exists.

**web-01**
- `net.ipv4.tcp_syncookies` is set to 0 instead of 1.

Detailed findings are documented in `DIFFERENCES.md`, and the checker output is available in `tools/results.txt`.

## Repair Plan

`REPAIRS.md` documents proposed Linux commands to address the identified differences.

The repair proposals cover:

- SSH security hardening on `api-01`.
- Reviewing and removing the unauthorized account from `api-01` and `api-02`.
- Enabling TCP SYN cookies on `web-01`.
- Post-repair verification and safety precautions.

**Important:** These commands are documentation only. No real server configuration was changed.

## Explanation

`EXPLANATION.md` provides the findings, security implications, and benefits of automated configuration checking.

## Project Safety

- All server information is based on the supplied synthetic snapshots.
- No production servers were accessed.
- No real user accounts were modified.
- No repair commands were executed on production systems.

## Submission

**Task:** Server Configuration as Code  
**Repository:** [Bilaal-Ahmed/torodo-server-configuration-as-code](https://github.com/Bilaal-Ahmed/torodo-server-configuration-as-code)

All project findings, checker scripts, results, and repair documentation are available in this public repository.

---

*This project was completed as part of the Torodo DevOps certificate task.*
