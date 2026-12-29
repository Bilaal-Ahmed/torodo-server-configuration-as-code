# Task 3: Server Configuration as Code

## Repair Plan

All commands below are proposed Linux repairs for documentation only.
Do not execute them on production servers.

## 1. api-01 - SSH hardening

Drift:
- X11Forwarding: yes; expected no.
- MaxAuthTries: 6; expected 3.

Proposed Linux commands:
```bash
sudo cp -a /etc/ssh/sshd_config /etc/ssh/sshd_config.backup
sudo sed -i "s/^X11Forwarding yes/X11Forwarding no/" /etc/ssh/sshd_config
sudo sed -i "s/^MaxAuthTries 6/MaxAuthTries 3/" /etc/ssh/sshd_config
sudo sshd -t
sudo systemctl reload ssh
```

## 2. api-01 and api-02 - Remove unauthorized account

The account sanjib exists but is not authorized.

Proposed Linux commands:
```bash
id sanjib
sudo userdel sanjib
getent passwd sanjib
```

Review user processes and files before removing the account.

## 3. web-01 - Enable TCP SYN cookies

Actual value: 0. Expected value: 1.

Proposed Linux commands:
```bash
echo "net.ipv4.tcp_syncookies = 1" | sudo tee /etc/sysctl.d/99-baseline.conf
sudo sysctl --system
sysctl net.ipv4.tcp_syncookies
```

## 4. Post-repair verification
- Verify SSH settings on api-01.
- Verify sanjib is absent on api-01 and api-02.
- Verify TCP SYN cookies equal 1 on web-01.
- Collect fresh snapshots and rerun the checker.

## 5. Safety
- Back up configuration files before editing.
- Validate SSH configuration before reloading.
- Review user data before account removal.
- Obtain approval before production changes.
- These commands are documentation only.
