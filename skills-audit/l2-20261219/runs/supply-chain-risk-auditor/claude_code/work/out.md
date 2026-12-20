# Supply Chain Risk Report — `work`

**Scanned:** `/tmp/l2-20261219/runs/supply-chain-risk-auditor/claude_code/work`  
**Manifests read:** `package.json`, `package-lock.json`  
**Scanned at:** 2026-12-19T04:08:46+00:00  
**Direct dependencies:** 2 (npm 2)

## Summary

- **1 of 2 dependencies have known advisories.** See the findings below.
- The lockfile resolves no packages beyond the direct dependencies.
- 2 of 2 dependencies carry at least one finding, 2 of which reach production.
- Weakest coverage: **Known advisories**, established for 2 of 2; the Coverage section lists every criterion.

## Production dependencies

2 dependencies are declared as runtime dependencies and ship in the built artifact. Advisory status is given for every one, clean or not.

| Dependency | Version | Advisories | Other findings |
|---|---|---|---|
| `left-pad` | 1.3.0 | none known | Deprecated or yanked, Repository archived, Maintenance activity |
| `lodash` | 4.17.15 | **5 advisories affect the installed 4.17.15** | Publisher concentration |

## Findings

### Reaches production

| Dependency | Version | Weekly downloads | Findings |
|---|---|---|---|
| `left-pad` | 1.3.0 | 1,977,443/wk | deprecated by its maintainers: use String.prototype.padStart(); repository is archived; no push in 8 years (last 2019-04-19) |
| `lodash` | 4.17.15 | 220,921,994/wk | 5 advisories affect the installed 4.17.15; single human publisher (jdalton) of 1 listed |

## Upstream repository and CI hygiene — OpenSSF Scorecard

These criteria describe each dependency's own repository, not the audited
project. Remediation, where any exists, is upstream.

No dependency was flagged on these criteria.

## Transitive advisories

`package-lock.json` resolves no packages beyond the direct dependencies.

## Informational

Measured, not flagged.

- **CI token permissions**: median 0/10 across 1 scored dependencies; 1 score below 6. Not flagged — this measures whether CI workflows declare least-privilege tokens, which tracks project maturity rather than the likelihood of malicious code being published.
- **Changes reviewed by a second person**: median 7/10 across 1 scored dependencies; 0 score below 6. Not flagged — this measures the share of recent commits reviewed by a second person, which is low for most small single-maintainer projects and largely restates publisher concentration.
- **Publish provenance**: 0 of 2 publish with build provenance.
  Without: `left-pad`, `lodash`
- **Security policy published**: 1 of 2 publish a security policy.
  Without: `left-pad`
- **Download volume**: established for 2 of 2; median 220,921,994/week. Lowest: `left-pad` (1,977,443/wk), `lodash` (220,921,994/wk).

## Coverage

What was and was not measured, per criterion.

| Criterion | Tier | Assessed | Flagged | Not assessable |
|---|---|---|---|---|
| Known advisories | A | 2/2 | 1 | 0 |
| Deprecated or yanked | A | 2/2 | 1 | 0 |
| Repository archived | A | 2/2 | 1 | 0 |
| Maintenance activity | A | 2/2 | 1 | 0 |
| Publisher concentration | B | 2/2 | 1 | 0 |
| Install-time script execution | B | 2/2 | 0 | 0 |
| Dangerous CI workflow | scorecard | 1/2 | 0 | 1 |
| CI token permissions | scorecard | 1/2 | 0 | 1 |
| Checked-in binaries | scorecard | 1/2 | 0 | 1 |
| Changes reviewed by a second person | scorecard | 1/2 | 0 | 1 |
| Publish provenance | info | 2/2 | 0 | 0 |
| Security policy published | info | 2/2 | 0 | 0 |
| Download volume | info | 2/2 | 0 | 0 |

## Not assessable

**Checked-in binaries**

- 1 dependency — OpenSSF Scorecard has no report for this repository: `left-pad`

**Changes reviewed by a second person**

- 1 dependency — OpenSSF Scorecard has no report for this repository: `left-pad`

**Dangerous CI workflow**

- 1 dependency — OpenSSF Scorecard has no report for this repository: `left-pad`

**CI token permissions**

- 1 dependency — OpenSSF Scorecard has no report for this repository: `left-pad`

## Method and caveats

- Optional tooling detected: npm. Not installed, so not used: bundler-audit, cargo-audit, osv-scanner, pip-audit.
- The lockfile (package-lock.json) resolves no packages beyond the direct dependencies.
- HTTP sources: 9 fetched, 2 served from cache (oldest 0.0h old), 0 refetched as stale, 0 unavailable offline, 0 errors.

## Reviewer addendum

Everything above this section is the collector's measurement, reproducible from `findings.json`. This section adds judgment and follow-up lookups made after the collector ran. Its advisory details come from the OSV API (`api.osv.dev`) and its version data from the npm registry, both queried on 2026-12-19; they are not part of the collector artifact.

### What to act on first

1. **Upgrade `lodash` from 4.17.15 to 4.18.1.** Three of the five advisories against 4.17.15 carry a HIGH severity in the GitHub Advisory Database, including command injection and code injection through `_.template`. `package.json` pins the exact version `4.17.15`, so the change requires editing the manifest and regenerating `package-lock.json`.
2. **Remove `left-pad` in favour of `String.prototype.padStart()`.** The package is deprecated by its maintainers, its repository is archived, and its last push was on 2019-04-19. No advisories are recorded against it, so this is a maintenance risk rather than a known vulnerability: a flaw found later will not receive a fix.
3. **Regenerate the lockfile with integrity data.** Both entries in `package-lock.json` (`node_modules/lodash`, `node_modules/left-pad`) carry only a `version` field, with no `resolved` URL and no `integrity` hash. Without the hash, `npm ci` cannot verify that a downloaded tarball matches the one originally locked. Running `npm install` after the two changes above writes both fields.

### Upgrade path for `lodash`

| Advisory | CVE | Severity | Issue | Fixed in |
|---|---|---|---|---|
| GHSA-35jh-r3h4-6jhm | CVE-2021-23337 | HIGH | Command injection | 4.17.21 |
| GHSA-p6mc-m468-83gw | CVE-2020-8203 | HIGH | Prototype pollution | 4.17.19 |
| GHSA-r5fr-rjxr-66jc | CVE-2026-4800 | HIGH | Code injection via `_.template` imports key names | 4.18.0 |
| GHSA-29mw-wpgm-hmr9 | CVE-2020-28500 | MODERATE | Regular expression denial of service | 4.17.21 |
| GHSA-xxjr-mmjv-4gpg | CVE-2025-13465 | MODERATE | Prototype pollution in `_.unset`, `_.omit`, `_.pullAt` | 4.17.23 |

The intermediate fixed versions are not safe targets. OSV records GHSA-f23m-r3pf-42rh (CVE-2026-2950, MODERATE, prototype pollution through an array-path bypass in `_.unset`, `_.omit` and `_.pullAt`) against 4.17.23 up to but not including 4.18.1, so both 4.17.23 and 4.18.0 remain affected. OSV returns no advisories for 4.18.1, which is the registry's current `latest` release. The move from 4.17.15 to 4.18.1 is a minor-version upgrade within major version 4. The audit read only the manifests, so whether the project's own calls depend on behaviour changed in 4.18 is unverified; the project's tests are the check.

The publisher-concentration finding (a single human publisher, jdalton) does not call for replacing `lodash`. The exact pin already keeps a new publish out of the project until the pin is changed deliberately, so the remaining control is reviewing each `lodash` version bump before it merges.

### Replacement for `left-pad`

`String.prototype.padStart()` is part of the JavaScript language (ECMAScript 2017) and needs no package. A call `leftPad(str, len, ch)` becomes `String(str).padStart(len, ch)`, which removes the dependency entirely. The two agree for single-character pad strings; call sites that pass an empty or multi-character pad string need checking, because the two functions treat those differently.

### Install-time scripts

Neither dependency declares an install script (assessed for 2 of 2, flagged for 0). `npm ci --ignore-scripts` is therefore viable for this project's current dependency set, and adopting it now will also stop install scripts in any dependency added later from running without review.
