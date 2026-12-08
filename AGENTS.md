# Repository instructions

- Follow [CONTRIBUTING.md](CONTRIBUTING.md). Run `make check` after changes and `make release` when changing the release tooling or starter bundles.
- Preserve the one-page technical resume example and both starters, the two-page academic CV example, and US Letter output. Use XeLaTeX and keep the starter contact details and metadata as placeholders.
- Preserve factual content in the examples. Verify names, dates, publications, links, and claims against an authoritative source before editing them.
- Regenerate the example PDFs and preview PNGs with `make previews` when their rendered output changes. Commit those files under `docs/` with the source changes. Keep local build outputs and release assets out of Git.
