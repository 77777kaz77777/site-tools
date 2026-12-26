# site-tools

Shared Zensical / GitHub Pages build tooling and reusable workflow for:

- [`77777kaz77777/linux-environment-automation`](https://github.com/77777kaz77777/linux-environment-automation)
- [`77777kaz77777/documentation-and-cheat-sheets`](https://github.com/77777kaz77777/documentation-and-cheat-sheets)

## What's in here

| Path | Purpose |
| --- | --- |
| `.github/workflows/zensical-pages.yml` | Reusable workflow that builds a Zensical site, runs post-build helpers, and deploys to GitHub Pages. |
| `scripts/generate_redirects.py` | Generates HTML redirect pages for old URLs listed in `redirects.yml` (`site`, `--config`, `--mkdocs`). |
| `scripts/finish_site.py` | Adds Open Graph / Twitter link-preview tags, rebuilds `404.html` from the home page cards, and removes code line numbers from the Tab order. |
| `requirements.txt` | Pinned `zensical` and `pyyaml` versions used by the build job. |

## Usage

Replace your site's Pages workflow with a caller pointing at a tagged release:

```yaml
---
name: Deploy Zensical
on:
  push:
    branches: [main]
  workflow_dispatch:
permissions:
  contents: read
concurrency:
  group: pages
  cancel-in-progress: false
jobs:
  pages:
    uses: 77777kaz77777/site-tools/.github/workflows/zensical-pages.yml@v1
    permissions:
      contents: read
      pages: write
      id-token: write
    with:
      prebuild: python tools/generate_site_config.py
      redirects: redirects.yml
      # Optional:
      # postbuild: python tools/strip_generated_edit_links.py site
      # tools-ref: v1
```

> **Note:** Keep `tools-ref` equal to the `@ref` used in `uses:` so the workflow and the checked-out scripts/requirements come from the same version.

## Inputs

| Input | Default | Description |
| --- | --- | --- |
| `prebuild` | `''` | Command run before `zensical build`. |
| `postbuild` | `''` | Command run after `generate_redirects.py` and before `finish_site.py`. |
| `redirects` | `redirects.yml` | Path to the redirects YAML file. |
| `python-version` | `3.x` | Python version passed to `actions/setup-python`. |
| `tools-ref` | `v1` | Git ref of `site-tools` to check out. Must match the `@ref` on `uses:`. |

## Releasing

1. Commit and push changes to `main` (and make sure CI passes).
2. Tag the release commit with a semantic version (for example, `v1.0.1`) and move the major tag (`v1`):

   ```bash
   git tag v1.0.1
   git tag -f v1
   git push origin v1.0.1
   git push origin -f v1
   ```

   For breaking changes, create a new major tag (`v2.0.0` and `v2`) instead of moving `v1`.

## License

MIT — see [LICENSE](LICENSE).
