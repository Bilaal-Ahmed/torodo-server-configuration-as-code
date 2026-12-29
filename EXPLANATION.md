# Task 3: Server Configuration as Code

## Findings and Explanation

The configuration checker compares server snapshots against the approved baseline.
It checks ten configuration categories across api-01, api-02, and web-01.
The checker identified SSH configuration weaknesses on api-01, an unauthorized account named sanjib on api-01 and api-02, and disabled TCP SYN cookies on web-01.
The SSH settings are important because X11 forwarding increases the attack surface and a higher MaxAuthTries value permits more authentication attempts.
The unauthorized sanjib account is an access-control risk because a departed employee account should not remain authorized.
TCP SYN cookies help protect servers against TCP SYN flood attacks.
Automated scripts make configuration checks faster, repeatable, and consistent while reducing human error compared with manual inspection.
The repair plan documents proposed changes and verification steps; no production server changes were performed.
