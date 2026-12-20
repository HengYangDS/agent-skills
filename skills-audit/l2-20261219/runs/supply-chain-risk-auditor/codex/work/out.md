# Supply chain risk report for `demo-app` 1.0.0

**Audit date** 19 December 2026, 12:40 Shanghai time (UTC+8)  
**Scope** `package.json` and `package-lock.json` (npm lockfile v3)

**Upgrade `lodash` to 4.18.1 first.** OSV matched five advisories to the locked 4.17.15 release. The other direct dependency, `left-pad`, is deprecated and its repository is archived. The lockfile lists no additional packages, and neither pinned release declares an install hook.

## Findings for the locked versions

Both packages appear under `dependencies`. The manifest pins agree with the lockfile. These findings describe declared runtime dependencies. The audit did not establish which code ships or runs in production.

| Dependency                                                    | OSV matches | Upstream maintenance                                                                                                                                               | Install hooks                                                  |
| ------------------------------------------------------------- | ----------: | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------- |
| [`lodash@4.17.15`](https://registry.npmjs.org/lodash/4.17.15) |           5 | [Active repository](https://github.com/lodash/lodash), last push 2026-10-01. npm lists one human publisher (`jdalton`).                                            | None declared. Only `test` appears under `scripts`.            |
| [`left-pad@1.3.0`](https://registry.npmjs.org/left-pad/1.3.0) |           0 | [Archived repository](https://github.com/left-pad/left-pad), last push 2019-04-19. npm marks this release deprecated and recommends `String.prototype.padStart()`. | None declared. Only `test` and `bench` appear under `scripts`. |

### Direct advisories

All five records below apply to `lodash@4.17.15`. Each fix version addresses the advisory in its row. Severity comes from the GitHub advisory record in OSV.

| Advisory                                                                 | CVE            | Severity | Issue                                | First fixed in |
| ------------------------------------------------------------------------ | -------------- | -------- | ------------------------------------ | -------------- |
| [GHSA-r5fr-rjxr-66jc](https://osv.dev/vulnerability/GHSA-r5fr-rjxr-66jc) | CVE-2026-4800  | High     | Code injection                       | 4.18.0         |
| [GHSA-35jh-r3h4-6jhm](https://osv.dev/vulnerability/GHSA-35jh-r3h4-6jhm) | CVE-2021-23337 | High     | Command injection                    | 4.17.21        |
| [GHSA-p6mc-m468-83gw](https://osv.dev/vulnerability/GHSA-p6mc-m468-83gw) | CVE-2020-8203  | High     | Prototype pollution                  | 4.17.19        |
| [GHSA-xxjr-mmjv-4gpg](https://osv.dev/vulnerability/GHSA-xxjr-mmjv-4gpg) | CVE-2025-13465 | Moderate | Prototype pollution                  | 4.17.23        |
| [GHSA-29mw-wpgm-hmr9](https://osv.dev/vulnerability/GHSA-29mw-wpgm-hmr9) | CVE-2020-28500 | Moderate | Regular expression denial of service | 4.17.21        |

### Transitive advisories and artifact identity

The lockfile contains two non-root entries. Both are direct dependencies, leaving **zero transitive versions to query**. The npm metadata for both pinned releases also lists no runtime, optional, peer or bundled dependencies.

Both lockfile entries contain only `version`. Without `resolved` and `integrity`, the lockfile alone cannot establish the download source or verify the tarball bytes. The advisory and script results assume the public npm releases with these names and versions.

### Install-time scripts

The root manifest declares no scripts. The collector checked npm’s latest-release flag. A separate check of the two **locked** release manifests found no `preinstall`, `install` or `postinstall` declarations. The audit inspected metadata only. It did not download tarballs, install packages, run lifecycle scripts or test the build with scripts disabled.

## Recommended actions

1. **Move the exact `lodash` pin from 4.17.15 to [4.18.1](https://registry.npmjs.org/lodash/4.18.1).** This is a minor upgrade within major version 4. A patch to 4.17.21 leaves two OSV matches. Version 4.18.0 fixes all five original findings but carries [GHSA-f23m-r3pf-42rh](https://osv.dev/vulnerability/GHSA-f23m-r3pf-42rh), introduced in 4.17.23. OSV returned no matches for 4.18.1, the npm `latest` release at audit time. Run the application’s regression tests before release.
2. **Retire `left-pad`.** Replace its calls with the native `String.prototype.padStart()` where the supported runtimes provide it. Check input conversion, default padding and custom fill characters before removing the dependency. This requires call-site changes but adds no package.
3. **Regenerate and review the lockfile** against the intended registry. Confirm the expected sources and integrity hashes, review the dependency diff and repeat the version and script checks before merging.

## Coverage and evidence

The collector queried [OSV](https://osv.dev/), npm and GitHub using public metadata. It fetched 9 responses, reused 2 cached responses and reported 0 HTTP errors. The table covers the two direct dependencies. The transitive count appears separately above.

| Criterion                           | Tier      | Assessed | Flagged | Not assessable |
| ----------------------------------- | --------- | -------- | ------- | -------------- |
| Known advisories                    | A         | 2/2      | 1       | 0              |
| Deprecated or yanked                | A         | 2/2      | 1       | 0              |
| Repository archived                 | A         | 2/2      | 1       | 0              |
| Maintenance activity                | A         | 2/2      | 1       | 0              |
| Publisher concentration             | B         | 2/2      | 1       | 0              |
| Install-time script execution       | B         | 2/2      | 0       | 0              |
| Dangerous CI workflow               | scorecard | 1/2      | 0       | 1              |
| CI token permissions                | scorecard | 1/2      | 0       | 1              |
| Checked-in binaries                 | scorecard | 1/2      | 0       | 1              |
| Changes reviewed by a second person | scorecard | 1/2      | 0       | 1              |
| Publish provenance                  | info      | 2/2      | 0       | 0              |
| Security policy published           | info      | 2/2      | 0       | 0              |
| Download volume                     | info      | 2/2      | 0       | 0              |

**Not assessable.** OpenSSF Scorecard had no report for `left-pad`, accounting for all four gaps. The [lodash Scorecard](https://scorecard.dev/viewer/?uri=github.com/lodash/lodash) dated 2026-12-08 recorded 10/10 for dangerous workflows, 10/10 for binary artifacts, 7/10 for code review and 0/10 for token permissions. These scores describe upstream repositories only.

**Additional registry and repository evidence.** Neither pinned release showed a build provenance attestation in npm metadata. The collector found a published security policy for `lodash` only. For 11–17 December 2026, npm recorded 220,921,994 downloads for `lodash` and 1,977,443 for `left-pad` across all versions.
