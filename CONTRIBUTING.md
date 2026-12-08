# Contributing

Contributions should preserve readable typography, clean text extraction, and a low-friction Overleaf workflow.

## Setup

Follow [Build Locally](README.md#build-locally) to create a Python virtual environment, install the verification dependency, and run `make check`.

## Before A Pull Request

1. Run `make check` to compile all four TeX entry points and run the PDF and release tests.
2. Inspect every changed page at normal zoom and in grayscale.
3. Confirm section labels, dates, links, and long lines do not collide or clip.
4. Regenerate `docs/*.pdf` and preview PNGs with `make previews` when output changes.
5. Review extracted text for reading order and uncommon-character failures.
6. Update documentation and `CHANGELOG.md` when behavior changes.

## Scope

- Keep template changes focused and generally useful.
- Preserve the one-page contract for both resume files and the CV starter.
- Preserve the two-page example CV unless a pull request explicitly justifies a structural change.
- Avoid optional fonts, shell escape, or platform-specific packages without a strong reason.
- Do not include customized resumes with private contact details in issues or fixtures.
- Retain third-party attribution and embedded class notices.

## Generated Files

The example PDFs and first-page PNGs are committed so visitors can inspect the templates without compiling LaTeX. They must correspond to the current example sources. Starter PDFs and ZIPs ship as release assets.

## Publish a release

1. Update `CHANGELOG.md` in the release PR. After it merges, fetch `main` and find the successful CI run for the commit you intend to tag.

   ```sh
   git fetch origin
   sha=$(git rev-parse origin/main)
   gh run list --workflow ci.yml --branch main --commit "$sha" --status success
   ```

2. Set `run_id` to that run's ID. From a checkout of the same commit, download its `release-assets` artifact into a fresh directory and verify all seven files.

   ```sh
   assets=$(mktemp -d)
   gh run download "$run_id" --name release-assets --dir "$assets"
   python3 scripts/release.py verify "$assets"
   ```

3. Set `tag` to an unused version tag and `notes_file` to the release notes prepared from that version's changelog entry. Create the release at the same commit with the verified files.

   ```sh
   gh release create "$tag" --target "$sha" --title "$tag" --notes-file "$notes_file" \
     "$assets/resume-example.pdf" "$assets/cv-example.pdf" \
     "$assets/resume-starter.pdf" "$assets/cv-starter.pdf" \
     "$assets/resume-template.zip" "$assets/cv-template.zip" "$assets/SHA256SUMS"
   ```

## Reporting Problems

Use the structured issue form and include the affected document, compiler, TeX distribution, minimal reproduction, and sanitized log. Remove personal information from screenshots and customized source.

Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).
