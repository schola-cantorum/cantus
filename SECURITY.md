# Security Policy

Cantus runs model-driven agents, exposes an optional HTTP server (`cantus
serve`), and connects to messaging channels. Each of those handles untrusted
input and moves secrets like API keys and channel tokens, so a bug here can do
damage. We take reports seriously even though this is a teaching project
maintained by volunteers.

## Supported versions

Security fixes land in the newest release only. Older versions do not
receive backports — upgrade to the newest `cantus-agent` release to stay
covered.

| Version | Supported |
| ------- | --------- |
| newest release (currently 0.7.2) | ✅ |
| any earlier version | ❌ — upgrade to the latest release |

Colab is the exception: it is paused at 0.7.1, which receives no fixes. Do not
write credentials into a notebook, and do not run `cantus serve` on Colab without
authentication.

Because cantus versions are immutable Git tags, a fix always ships as a new tag,
never as a moved one.

## Reporting a vulnerability

**Do not open a public issue for a security problem.** Public issues disclose
the weakness before a fix exists.

Instead, report privately through GitHub:

1. Go to the repository's **Security** tab.
2. Choose **Report a vulnerability** to open a
   [private security advisory](https://github.com/schola-cantorum/cantus/security/advisories/new).
3. Describe the issue, the affected version, and a reproduction if you have one.

Please include enough detail to reproduce: the cantus version, the provider or
channel involved, and the smallest example that triggers the problem.

## What to expect

- We aim to acknowledge a report within a week, subject to volunteer capacity.
- If the report is valid, we will work on a fix, agree on a disclosure timeline
  with you, and credit you in the release notes unless you prefer to stay
  anonymous.
- If we decide the report is out of scope, we will explain why.

## Scope notes

- Treat any API keys, bearer tokens, or channel secrets as secrets: never commit
  them, and never paste them into issues or advisories.
- CI checks tracked files for developer paths, and the documentation site for
  some shapes of credentials. It does not find every secret, so check your own
  changes before you push them.
