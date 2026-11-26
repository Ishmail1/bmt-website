# Private preview of the coded BMT site

This `preview` branch is the working copy for changes that should be reviewed
before they go live. The live site on `main` (businessmoverstechnology.com,
GitHub Pages) must not be changed until Ish says so.

The hosted preview is an unlisted GitHub Pages site in a separate repository
with a hard-to-guess name. It is not password-protected. Search engines are
asked not to index it (noindex meta + disallow-all robots.txt). The preview
build also strips the live GA4 tag.

Do not point Ishmail1/bmt-website GitHub Pages at this branch.

To update the hosted preview after committing here, run
`scripts/deploy-preview.sh` (or ask Gian). That script applies the preview
guards and publishes to the unlisted host; it never pushes to `main` and never
changes Pages settings on this repository.
