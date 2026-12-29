# Task 3: Server Configuration as Code

## Baseline Drift Report

Snapshots checked: api-01, api-02, web-01  
Total checks: 30  
OK checks: 26  
Different checks: 4 categories  
Individual deviations: 5

## Findings

| Server | Category | Actual value | Expected value | Classification |
|---|---|---|---|---|
| api-01 | SSH | X11Forwarding yes | no | Repair |
| api-01 | SSH | MaxAuthTries 6 | 3 | Repair |
| api-01 | Authorized accounts | sanjib exists | sanjib absent | Repair |
| api-02 | Authorized accounts | sanjib exists | sanjib absent | Repair |
| web-01 | Kernel | net.ipv4.tcp_syncookies = 0 | 1 | Repair |

## Investigation Notes

OPS-NOTES.md records that Sanjib had left the organization and
account removal was planned for the remaining servers. His presence
on api-01 and api-02 is therefore a known outstanding cleanup item.

No allowed exception was identified for the five deviations above.

## Summary

The automated checker found four categories of drift across three
servers. These represent five individual configuration differences.
All five require correction to match the applicable baseline.
