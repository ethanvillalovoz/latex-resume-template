# LaTeX Resume + Academic CV

[![CI](https://github.com/ethanvillalovoz/latex-resume-template/actions/workflows/ci.yml/badge.svg)](https://github.com/ethanvillalovoz/latex-resume-template/actions/workflows/ci.yml)
[![MIT License](https://img.shields.io/badge/license-MIT-171717)](LICENSE)

A one-page technical resume and an academic CV, each with a filled example and a starter with placeholders. Both use XeLaTeX and produce PDFs with selectable text.

| Technical resume | Academic CV |
| --- | --- |
| [![Technical resume preview](docs/preview.png)](docs/resume.pdf) | [![Academic CV preview](docs/cv-preview.png)](docs/cv.pdf) |
| [Example PDF](docs/resume.pdf) · [Starter source](src/starter-resume.tex) | [Example PDF](docs/cv.pdf) · [Starter source](src/cv/starter-cv.tex) |

## Download and use in Overleaf

1. Open the [latest release](https://github.com/ethanvillalovoz/latex-resume-template/releases/latest). Download `resume-template.zip` or `cv-template.zip` from **Assets**. The release also includes PDFs of both examples and both starters.
2. In Overleaf, choose **New Project > Upload Project** and upload the ZIP.
3. Select XeLaTeX as the compiler and compile `main.tex`. Keep `res.cls` beside it in the CV project.

Replace the placeholder contact details and PDF metadata before sharing your document. See the [layout rationale](docs/ABOUT.md) and [FAQ](docs/FAQ.md) for customization and text extraction guidance.

## Build locally

Install Python 3, Make, and TeX Live with XeLaTeX and `latexmk`.

```sh
git clone https://github.com/ethanvillalovoz/latex-resume-template.git
cd latex-resume-template
python3 -m venv .venv
. .venv/bin/activate
make install
make check
```

`make check` builds the four sources in `src/`, verifies page counts, US Letter geometry, metadata and text extraction, and tests the release tooling. Run `make release` to compile the extracted starter ZIPs and build all seven release assets in `dist/`.

Install Poppler for `pdftoppm` and run `make previews` to update the example PDFs and preview images after a visual change. See [Contributing](CONTRIBUTING.md) for verification and release steps.

## License and attribution

Original contributions use the [MIT License](LICENSE). The resume is based on Jake's Resume and the CV uses the classic `res.cls`. See [Third-Party Notices](THIRD_PARTY_NOTICES.md) for attribution and terms.
