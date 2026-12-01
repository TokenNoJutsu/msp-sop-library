# Contributing

Thanks for helping keep MSP runbooks current. The library is only useful if
admins can trust what they paste, so the rules are strict.

## Where your SOP goes

The library has two sections. **Community SOPs** (`community/`) are open to
everyone: that is where your pull request goes. **Curated SOPs** (`curated/`) are
written and maintained by MSP Stockroom only, and a check closes off any pull
request from outside contributors that touches them, or `tools/`, `templates/`
or `.github/`. Spotted a problem in a curated SOP? Open an issue, or follow
SECURITY.md if it could cause harm.

Put a new SOP at `community/<area>/<slug>.md`, for example
`community/firewalls/review-inbound-rules.md`. Lower-case letters, digits and
hyphens only.

## Before you start

- Use the template in `templates/sop-template.md`. One task per SOP.
- Write for a tech who has never seen this client: plain steps, what "done" looks like.
- **Never include anything real**: no client names, hostnames, public IPs, domains,
  tenant IDs, usernames or screenshots from a real environment.
  Use 192.0.2.x, 198.51.100.x, 203.0.113.x, 2001:db8::, example.com/.net/.org
  and `<Placeholders>`.

## Code and configs

- Code goes in fenced blocks with a language tag. It is shown as text and never run by the site.
- No download-and-run, no encoded commands, no disabling protections without a
  stated reason and a Rollback step.
- Say what you tested it on in `tested_on`.
- Run the scan before you open a PR: `python3 tools/sop_scan.py community/`

## Pull requests

- Sign off every commit (`git commit -s`), which certifies the
  Developer Certificate of Origin.
- Fill in the PR template. Explain every FLAG the scan raises.
- Prose-only changes need one maintainer. Anything with code needs two.

## Licenses

- Prose: CC BY-SA 4.0. Code and configs inside SOPs: MIT-0. Site tooling: MIT.
  See LICENSE.md.
