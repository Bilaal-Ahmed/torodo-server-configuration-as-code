import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVERS = {
    "api-01": {"role": "api", "services": ["nginx", "kathavan-api"]},
    "api-02": {"role": "api", "services": ["nginx", "kathavan-api"]},
    "web-01": {"role": "web", "services": ["nginx"]},
}

PACKAGES = {
    "openssh-server": "1:8.9p1-3ubuntu0.11",
    "openssl": "3.0.2-0ubuntu1.19",
    "chrony": "4.2-2ubuntu2",
    "unattended-upgrades": "2.8ubuntu1",
    "prometheus-node-exporter": "1.3.1-1ubuntu0.22.04.2",
    "rsyslog": "8.2112.0-2ubuntu2.2",
    "curl": "7.81.0-1ubuntu1.20",
}
FORBIDDEN = {"telnetd", "rsh-server"}
SERVICES = {
    "ssh", "cron", "rsyslog", "chrony",
    "unattended-upgrades", "prometheus-node-exporter"
}
SSH_EXPECTED = {
    "PermitRootLogin": "no",
    "PasswordAuthentication": "no",
    "PubkeyAuthentication": "yes",
    "X11Forwarding": "no",
    "MaxAuthTries": "3",
    "AllowTcpForwarding": "no",
    "ClientAliveInterval": "300",
    "ClientAliveCountMax": "2",
}
SYSCTL_EXPECTED = {
    "net.ipv4.tcp_syncookies": "1",
    "kernel.randomize_va_space": "2",
    "fs.file-max": "2097152",
    "net.ipv4.conf.all.accept_redirects": "0",
}
API_SYSCTL = {
    "net.core.somaxconn": "8192",
    "net.ipv4.ip_local_port_range": "10240 65000",
}

EXPECTED_USERS = {
    "nodeexp": ("998", "nodeexp", "/usr/sbin/nologin"),
    "ubuntu": ("1000", "adm,sudo,ubuntu", "/bin/bash"),
    "deploy": ("1001", "deploy", "/bin/bash"),
    "debasish": ("1101", "adm,sudo", "/bin/bash"),
    "lipsa": ("1102", "adm", "/bin/bash"),
    "farhan": ("1103", "adm,sudo", "/bin/bash"),
}
API_USER = {"kathavan": ("1100", "kathavan", "/usr/sbin/nologin")}


def read_lines(path):
    return path.read_text(encoding="utf-8").splitlines()


def parse_key_values(path):
    values = {}
    for line in read_lines(path):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    return values


def check_server(server, config):
    folder = ROOT / "snapshots" / server
    facts = json.loads((folder / "facts.json").read_text(encoding="utf-8"))
    packages = {}
    for line in read_lines(folder / "packages.txt"):
        parts = line.split(None, 1)
        if len(parts) == 2:
            packages[parts[0]] = parts[1].strip()

    services = {}
    for line in read_lines(folder / "services.txt"):
        parts = line.split()
        if len(parts) == 2:
            services[parts[0]] = parts[1]

    ssh = {}
    for line in read_lines(folder / "sshd_config"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) >= 2:
            key = parts[0].lower()
            # OpenSSH uses the first obtained value.
            ssh.setdefault(key, " ".join(parts[1:]))

    sysctl = parse_key_values(folder / "sysctl.conf")

    users = {}
    for line in read_lines(folder / "users.txt"):
        parts = line.strip().split(":")
        if len(parts) == 4:
            users[parts[0]] = (parts[1], parts[2], parts[3])

    expected_users = dict(EXPECTED_USERS)
    if config["role"] == "api":
        expected_users.update(API_USER)

    checks = []

    checks.append(("1. Time zone",
                   facts.get("timezone") == "Etc/UTC",
                   f"found: {facts.get('timezone')}"))

    package_errors = [
        f"{name}: expected {version}, found {packages.get(name, 'MISSING')}"
        for name, version in PACKAGES.items()
        if packages.get(name) != version
    ]
    checks.append(("2. Required package versions",
                   not package_errors, "; ".join(package_errors) or "all versions match"))

    forbidden_found = sorted(FORBIDDEN.intersection(packages))
    checks.append(("3. Forbidden packages",
                   not forbidden_found, f"found: {forbidden_found or 'none'}"))

    required_services = SERVICES.union(config["services"])
    service_errors = [
        f"{name}: {services.get(name, 'MISSING')}"
        for name in sorted(required_services)
        if services.get(name) != "running"
    ]
    checks.append(("4. Required running services",
                   not service_errors, "; ".join(service_errors) or "all required services running"))

    ssh_errors = [
        f"{key}: expected {value}, found {ssh.get(key.lower(), 'MISSING')}"
        for key, value in SSH_EXPECTED.items()
        if ssh.get(key.lower()) != value
    ]
    checks.append(("5. SSH settings",
                   not ssh_errors, "; ".join(ssh_errors) or "all settings match"))

    expected_sysctl = dict(SYSCTL_EXPECTED)
    if config["role"] == "api":
        expected_sysctl.update(API_SYSCTL)
    elif config["role"] == "web":
        expected_sysctl["net.core.somaxconn"] = "8192"

    sysctl_errors = [
        f"{key}: expected {value}, found {sysctl.get(key, 'MISSING')}"
        for key, value in expected_sysctl.items()
        if sysctl.get(key) != value
    ]
    checks.append(("6. Kernel settings",
                   not sysctl_errors, "; ".join(sysctl_errors) or "all settings match"))

    missing_users = sorted(set(expected_users) - set(users))
    unexpected_users = sorted(set(users) - set(expected_users))
    account_ok = not missing_users and not unexpected_users
    account_detail = f"missing: {missing_users or 'none'}; unexpected: {unexpected_users or 'none'}"
    checks.append(("7. Authorized accounts", account_ok, account_detail))

    uid_errors = [
        f"{name}: expected UID {details[0]}, found {users.get(name, ('MISSING','',''))[0]}"
        for name, details in expected_users.items()
        if name in users and users[name][0] != details[0]
    ]
    checks.append(("8. UIDs", not uid_errors, "; ".join(uid_errors) or "all UIDs match"))

    group_errors = [
        f"{name}: expected groups {details[1]}, found {users.get(name, ('','MISSING',''))[1]}"
        for name, details in expected_users.items()
        if name in users and users[name][1] != details[1]
    ]
    checks.append(("9. Groups", not group_errors, "; ".join(group_errors) or "all groups match"))

    shell_errors = [
        f"{name}: expected {details[2]}, found {users.get(name, ('','','MISSING'))[2]}"
        for name, details in expected_users.items()
        if name in users and users[name][2] != details[2]
    ]
    checks.append(("10. Login shells", not shell_errors, "; ".join(shell_errors) or "all shells match"))

    print(f"\n{'=' * 65}\nSERVER: {server}\n{'=' * 65}")
    for label, ok, detail in checks:
        print(f"{'OK' if ok else 'DIFFERENT':10} {label}")
        if not ok:
            print(f"           {detail}")

    return sum(not ok for _, ok, _ in checks)


def main():
    total_differences = 0
    for server, config in SERVERS.items():
        total_differences += check_server(server, config)

    print(f"\n{'=' * 65}")
    print(f"TOTAL DIFFERENT CHECKS: {total_differences}")
    print("Review each DIFFERENT result before proposing a repair.")


if __name__ == "__main__":
    main()
