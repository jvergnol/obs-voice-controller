# Security

This tool is designed for a trusted local workstation and binds to loopback. Avoid exposing it on a network. It has no authentication; other local processes and trusted local origins can submit commands. Opaque browser origins may read overlay events but cannot send commands through the browser API. Use the committed lockfile and review dependency updates before installation. Report a security issue privately to the maintainer via GitHub's private vulnerability reporting if enabled; do not include recordings or secrets in a public issue.
