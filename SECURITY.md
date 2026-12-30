# Security Policy

## Supported Versions

`main` is the only maintained line. This is a pre-1.0 reference blueprint; no versioned release is currently supported.

## Reporting a Vulnerability

Report suspected vulnerabilities privately:

- https://edific-systems.com/.well-known/security.txt
- mailto:hello@edific-systems.com

Include a clear description, reproduction steps, and any affected files or endpoints. Please do not open a public issue for a security report. We aim to acknowledge receipt within 2 business days.

## Scope and Data Boundary

This repository contains an offline evaluation skeleton and synthetic fixtures only. It ships no client data, no production credentials, and makes no outbound API calls. The Docker Compose file is a production blueprint, not a hardened deployment: pin every image and model digest, set unique secrets, and review the zero-egress profile before use. Do not deploy production on macOS.
