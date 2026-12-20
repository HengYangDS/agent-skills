# Codex plugin inventory

**7 marketplaces · 19 installed plugins · 16 enabled · 3 disabled**

Snapshot: 2026-12-19 23:45 (Asia/Shanghai). This session used `/opt/homebrew/bin/codex` (`codex-cli 0.179.0`) with Codex home `/Users/yheng/.codex`.

## Marketplaces

| Marketplace | Installed | Enabled | Disabled | Source | Resolved root |
| --- | ---: | ---: | ---: | --- | --- |
| `openai-primary-runtime` | 5 | 5 | 0 | Local | `/Users/yheng/.cache/codex-runtimes/codex-primary-runtime/plugins/openai-primary-runtime` |
| `openai-bundled` | 8 | 7 | 1 | Local | `/Users/yheng/.codex/.tmp/bundled-marketplaces/openai-bundled` |
| `claude-plugins-official` | 1 | 1 | 0 | Git: `https://github.com/anthropics/claude-plugins-official.git` | `/Users/yheng/.codex/.tmp/marketplaces/claude-plugins-official` |
| `ponytail` | 1 | 1 | 0 | Git: `https://github.com/DietrichGebert/ponytail.git` | `/Users/yheng/.codex/.tmp/marketplaces/ponytail` |
| `superpowers-marketplace` | 1 | 1 | 0 | Git: `https://github.com/obra/superpowers-marketplace.git` | `/Users/yheng/.codex/.tmp/marketplaces/superpowers-marketplace` |
| `openai-api-curated` | 3 | 1 | 2 | Not reported by the CLI | `/Users/yheng/.codex/.tmp/plugins` |
| `oh-my-codex-local` | 0 | 0 | 0 | Local | `/opt/homebrew/lib/node_modules/oh-my-codex` |

## Installed plugins

Each ID includes its marketplace after `@`. Local source paths are relative to that marketplace's resolved root. All installed rows report `installPolicy: AVAILABLE`.

| Plugin ID | Version | State | Plugin source | Auth policy |
| --- | --- | --- | --- | --- |
| `documents@openai-primary-runtime` | `26.1218.11356` | Enabled | Local: `plugins/documents` | `ON_USE` |
| `pdf@openai-primary-runtime` | `26.1218.11356` | Enabled | Local: `plugins/pdf` | `ON_USE` |
| `presentations@openai-primary-runtime` | `26.1218.11356` | Enabled | Local: `plugins/presentations` | `ON_USE` |
| `spreadsheets@openai-primary-runtime` | `26.1218.11356` | Enabled | Local: `plugins/spreadsheets` | `ON_USE` |
| `template-creator@openai-primary-runtime` | `26.1218.11356` | Enabled | Local: `plugins/template-creator` | `ON_USE` |
| `browser@openai-bundled` | `26.1215.41732` | Enabled | Local: `plugins/browser` | `ON_INSTALL` |
| `chrome@openai-bundled` | `26.1215.41732` | Enabled | Local: `plugins/chrome` | `ON_INSTALL` |
| `codex-app-tools@openai-bundled` | `26.1215.41732` | Enabled | Local: `plugins/codex-app-tools` | `ON_INSTALL` |
| `computer-use@openai-bundled` | `1.0.1002610` | Enabled | Local: `plugins/computer-use` | `ON_INSTALL` |
| `latex@openai-bundled` | `0.2.10` | Disabled | Local: `plugins/latex` | `ON_INSTALL` |
| `plan@openai-bundled` | `0.45.2` | Enabled | Local: `plugins/plan` | `ON_INSTALL` |
| `unified-computer-use@openai-bundled` | `26.1215.41732` | Enabled | Local: `plugins/unified-computer-use` | `ON_INSTALL` |
| `visualize@openai-bundled` | `1.1.0` | Enabled | Local: `plugins/visualize` | `ON_INSTALL` |
| `pyright-lsp@claude-plugins-official` | `1.0.0` | Enabled | Local: `plugins/pyright-lsp` | `ON_INSTALL` |
| `ponytail@ponytail` | `5.4.0` | Enabled | Git: `https://github.com/DietrichGebert/ponytail.git` (ref `main`) | `ON_INSTALL` |
| `superpowers@superpowers-marketplace` | `7.1.0` | Enabled | Git: `https://github.com/obra/superpowers.git` | `ON_INSTALL` |
| `codex-security@openai-api-curated` | `9eb71b6f` | Enabled | Local: `plugins/codex-security` | `ON_INSTALL` |
| `figma@openai-api-curated` | `9eb71b6f` | Disabled | Local: `plugins/figma` | `ON_INSTALL` |
| `notion@openai-api-curated` | `9eb71b6f` | Disabled | Local: `plugins/notion` | `ON_INSTALL` |

## Scope and evidence

Both read-only queries exited with status 0. The CLI warned that it could not create PATH aliases and continued. No marketplace, plugin, or setting was changed.

```sh
codex plugin marketplace list --json
codex plugin list --json
```

Only the `installed` array was counted. The query omitted `--available`, so zero installations does not mean an empty catalog. Enabled status and authentication policy do not establish that a plugin is authenticated or works at runtime.
