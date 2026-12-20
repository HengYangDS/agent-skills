# Supply Chain Risk Report — `work`

**Scanned:** `/private/tmp/l2-20261219/runs/supply-chain-risk-auditor/hermes/work`  
**Manifests read:** `package.json`, `package-lock.json`  
**Scanned at:** 2026-12-19T04:28:16+00:00  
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

## Analyst addendum

This section is analyst judgment added after the collector run. The sections above are
collector measurements; nothing below changes them. Advisory data in this section was
read from the GitHub Advisory Database, the lodash repository's security advisories,
OSV, and the npm registry on 2026-12-19.

### Priority

1. **Upgrade `lodash` 4.17.15 to 4.18.1.** This is the only advisory finding, and it
   includes three high-severity advisories on a production dependency.
2. **Remove `left-pad`.** It is deprecated and archived, and the language provides its
   function natively. It has no advisories, so this is a maintenance fix, not an urgent
   security fix.
3. **Regenerate the lockfile with integrity hashes** (see "Lockfile integrity" below).

### Upgrade path: `lodash`

| Advisory | CVE | Severity | Affected range | First patched |
|---|---|---|---|---|
| GHSA-p6mc-m468-83gw | CVE-2020-8203 | high | >= 3.7.0, < 4.17.19 | 4.17.19 |
| GHSA-35jh-r3h4-6jhm | CVE-2021-23337 | high | < 4.17.21 | 4.17.21 |
| GHSA-29mw-wpgm-hmr9 | CVE-2020-28500 | medium | >= 4.0.0, < 4.17.21 | 4.17.21 |
| GHSA-xxjr-mmjv-4gpg | CVE-2025-13465 | medium | >= 4.0.0, <= 4.17.22 | 4.17.23 |
| GHSA-r5fr-rjxr-66jc | CVE-2026-4800 | high | >= 4.0.0, <= 4.17.23 | 4.18.0 |

- The fix is a minor-version change within major 4; no major-version migration is
  required.
- **The target version is 4.18.1**, the current `latest` dist-tag. Stopping at 4.18.0
  leaves GHSA-f23m-r3pf-42rh (CVE-2026-2950, medium; prototype pollution in `_.unset`,
  `_.omit` and `_.pullAt`), which the lodash repository advisory lists as affecting
  `>= 4.17.23, < 4.18.1`. That advisory does not affect the installed 4.17.15, so it
  does not appear in the collector's count. For 4.18.1, a query of the GitHub Advisory
  Database returned zero advisories and OSV returned none.
- 4.18.0 changes behavior in two places, according to its release notes:
  `_.unset`/`_.omit` now refuse `constructor`/`prototype` path segments (calls that
  deleted such a property now return `false`), and `_.template` now throws on `imports`
  keys that contain forbidden identifier characters. Code that relies on either
  behavior will break on upgrade.
- The manifest pins `lodash` to an exact version (`"4.17.15"`). Keeping an exact pin at
  `"4.18.1"` stops automatic pickup of new releases, which limits exposure to the
  single-publisher concentration finding. The cost is that later security releases
  will also need a manual bump.
- GitHub's `affects=lodash@4.17.15` query also returns GHSA-8p5q-j9m2-g8wr
  (CVE-2021-41720). That advisory was withdrawn on 2021-10-01 and is not listed by
  OSV. Its exclusion from the advisory count above is correct.

### Replacement: `left-pad`

- The deprecation notice names `String.prototype.padStart()`, which is built into the
  language (ES2017). Replacing it adds no dependency.
- `padStart` is a string method, so a call site that passes a number or another
  non-string value needs an explicit `String(value).padStart(length, fill)`.
- The audited directory contains only manifests, so no call sites were located. Those
  call sites need to be found in the application source.

### Install-time scripts

- Both packages were assessed for install-time scripts, and neither declares one. The
  project's own `package.json` declares no `scripts`.
- `npm ci --ignore-scripts` therefore works for this tree as it stands, and it is
  costless here. Adopting it now blocks install scripts that future dependency changes
  may introduce. A dependency added later that needs a build step (for example, a
  native addon) will then need `npm rebuild <pkg>` run explicitly.

### Lockfile integrity

This observation comes from reading `package-lock.json` directly; it is not a collector
criterion.

- No lockfile entry carries a `resolved` URL or an `integrity` hash. Without them,
  `npm ci` has no recorded hash to check the downloaded tarballs against, so integrity
  depends on what the registry serves at install time.
- Running `npm install --package-lock-only` after the version changes above records both
  fields.
