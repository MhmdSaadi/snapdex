# Security Policy

## Supported versions

Security fixes are applied to the latest release on `main`.

## Reporting a vulnerability

Please do not open public GitHub issues for security vulnerabilities.

Report vulnerabilities privately through GitHub's [private vulnerability reporting](https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing-information-about-vulnerabilities/privately-reporting-a-security-vulnerability) for this repository. Include:

- A description of the issue and its impact
- Steps to reproduce
- Affected version or commit
- Any suggested fix or mitigation

Please allow time for a response before disclosing the issue publicly.

## Scope

Snapdex is designed for single-user, local use with no authentication. Exposing the service to the public internet without an authenticating reverse proxy and network restrictions is outside the intended threat model. Reports about missing authentication or intentional local-only defaults are still welcome, but please note the deployment context.
