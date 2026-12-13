# zynthian-ease

This repository has two roles for an **unofficial** fork / port of [zynthian](https://zynthian.org):

1. **The website** <https://hjanetzek.github.io/zynthian-ease/> (`docs/`, `mkdocs.yml`, `hooks/`):
   user-facing documentation of the Qt Quick UI and its features, installing on Nura, Arch Linux,
   ZynthianOS and desktops, developer tools, uniwidgets, and the releases. Built with MkDocs and
   Material for MkDocs, deployed to GitHub Pages by `.github/workflows/pages.yml` on every push
   to `main`.
2. **The releases** (`releases/`, `tools/ease-release.py`, `.github/workflows/release.yml` and
   `release-report.yml`): a release `ease-YYYY-MM-DD[-N]` is a set of component commits that
   nura-builds and arch-builds build under one name. It is cut by changing
   `releases/release.yml`; the finished release is committed as `releases/<release>.json` and
   tagged in the component repositories. How to cut one, the secrets and the file format:
   [releases/README.md](releases/README.md).

   The branch **`release-state`** holds the release workflows' state; it is not part of `main`.

The website's [Releases](https://hjanetzek.github.io/zynthian-ease/releases/) page is generated
from `releases/*.json` when the site is built.

## Preview locally

With [uv](https://docs.astral.sh/uv/):

```sh
uv run --no-project --with-requirements requirements.txt mkdocs serve      # http://127.0.0.1:8000/zynthian-ease/
```

## Look

The site follows the Qt UI's **EASE** theme: its colours, pill keys and the curved frame, with
the fonts Antonio, Barlow and JetBrains Mono. Dark by default, with a light scheme.

## Contributing

Notes for working on the site and the release files (build checks, screenshots, the content
rules): [AGENTS.md](AGENTS.md).
