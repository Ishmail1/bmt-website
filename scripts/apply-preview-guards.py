#!/usr/bin/env python3
"""Turn a copy of the live BMT static site into a noindex, no-analytics preview.

Only the destination directory is modified. The source tree (and the live
GitHub Pages site) are left untouched.

Usage:
  python3 apply-preview-guards.py --source /path/to/site --dest /path/to/out \\
      --base /<repo> --origin https://ishmail1.github.io/<repo>
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
from pathlib import Path

LIVE_ORIGINS = (
    "https://www.businessmoverstechnology.com",
    "http://www.businessmoverstechnology.com",
    "https://businessmoverstechnology.com",
    "http://businessmoverstechnology.com",
)

# Files/dirs never copied into a preview build.
SKIP_NAMES = {
    ".git",
    ".gitignore",
    ".github",
    ".vercel",
    "__pycache__",
    "build.py",
    "CNAME",
    "sitemap.xml",
    "scripts",
    "PREVIEW.md",
}
SKIP_SUFFIXES = {".pyc"}

# Cookie/class bootstrap from the live <head> script, with gtag removed.
NO_GA_BOOTSTRAP = """<script>(function(d){var c;try{c=localStorage.getItem("bmt_consent")}catch(e){}
d.className=d.className.replace("no-js","js")+(c==="granted"||c==="denied"?"":" cc-ask");
})(document.documentElement);</script>"""

# The live site's consent + GA bootstrap, from <script> through </script>.
# Keep this tight so we don't swallow unrelated scripts.
GA_SCRIPT_RE = re.compile(
    r"<script>window\.dataLayer=window\.dataLayer\|\|\[\];function gtag\(\)\{dataLayer\.push\(arguments\)\}.*?</script>",
    re.DOTALL,
)

ROBOTS_META = '<meta name="robots" content="noindex, nofollow, noarchive">'

# Root-relative path after a starting delimiter, but not //protocol-relative.
# Covers href="/x", src="/x", srcset="/x 1x, /y 2x", url(/x), url('/x'),
# content="/x", location.replace("/x"), http-equiv refresh url=/x
# Destination already-prefixed paths are left alone by the caller passing base.
PATH_RE = re.compile(
    r'(?P<prefix>["\'=]|\,\s|\()(?P<path>/(?!/))'
)



def should_skip(path: Path, source_root: Path) -> bool:
    rel_parts = path.relative_to(source_root).parts
    if any(p in SKIP_NAMES for p in rel_parts):
        return True
    if path.suffix in SKIP_SUFFIXES:
        return True
    return False


def insert_robots_meta(html: str) -> str:
    if re.search(r'<meta\b[^>]*name=["\']robots["\']', html, re.I):
        # Upgrade an existing robots meta (e.g. redirect stubs already have noindex).
        html = re.sub(
            r'<meta\b[^>]*name=["\']robots["\'][^>]*>',
            ROBOTS_META,
            html,
            count=1,
            flags=re.I,
        )
        return html
    # Prefer immediately after <head ...>
    new, n = re.subn(
        r"(<head\b[^>]*>)",
        r"\1" + ROBOTS_META,
        html,
        count=1,
        flags=re.I,
    )
    if n:
        return new
    return ROBOTS_META + html


def strip_ga(html: str) -> str:
    html, n = GA_SCRIPT_RE.subn(NO_GA_BOOTSTRAP, html)
    # Belt and braces: never leave the live measurement ID in the preview.
    html = html.replace("G-D9LSB6NF4L", "")
    html = re.sub(
        r"https://www\.googletagmanager\.com/gtag/js\?id=[^\"'\s]*",
        "",
        html,
    )
    return html


def prefix_root_paths(text: str, base: str) -> str:
    """Prefix root-relative paths with `base` (e.g. /repo). `base` has no trailing slash."""

    def repl(m: re.Match) -> str:
        path_start = m.group("path")  # always "/"
        # Look at the remainder after this match start to see the full path.
        # We only consumed the leading slash; that's enough: base + "/" + rest
        # becomes base + rest-with-slash, i.e. /repo/ + ...
        # Avoid double-prefixing.
        after = m.string[m.end() :]
        if after.startswith(base.lstrip("/") + "/") or after.startswith(base.lstrip("/") + '"') or after.startswith(base.lstrip("/") + "'"):
            # Already prefixed: "/repo/..." where we just matched the first slash.
            return m.group("prefix") + path_start
        return m.group("prefix") + base + path_start

    return PATH_RE.sub(repl, text)


def rewrite_html(html: str, origin: str, base: str) -> str:
    for live in LIVE_ORIGINS:
        html = html.replace(live, origin)
    html = strip_ga(html)
    html = insert_robots_meta(html)
    html = prefix_root_paths(html, base)
    return html


def write_preview_aux(dest: Path, origin: str, base: str) -> None:
    (dest / "robots.txt").write_text(
        "User-agent: *\nDisallow: /\n", encoding="utf-8"
    )
    # GitHub Pages ignores this; it's here if the folder is later imported to Netlify.
    (dest / "_headers").write_text(
        "/*\n  X-Robots-Tag: noindex, nofollow, noarchive\n", encoding="utf-8"
    )
    # Same for Vercel, including if someone claims a later Vercel deploy.
    (dest / "vercel.json").write_text(
        """{
  "headers": [
    {
      "source": "/(.*)",
      "headers": [
        { "key": "X-Robots-Tag", "value": "noindex, nofollow, noarchive" }
      ]
    }
  ]
}
""",
        encoding="utf-8",
    )
    (dest / ".nojekyll").write_text("", encoding="utf-8")
    # No sitemap on purpose (and none is advertised in robots.txt).


def copy_tree(source: Path, dest: Path) -> None:
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for root, dirs, files in os.walk(source):
        root_p = Path(root)
        # Prune skipped directories in-place so os.walk doesn't descend.
        dirs[:] = [d for d in dirs if d not in SKIP_NAMES and not d.startswith(".git")]
        rel_dir = root_p.relative_to(source)
        out_dir = dest if rel_dir == Path(".") else dest / rel_dir
        out_dir.mkdir(parents=True, exist_ok=True)
        for name in files:
            src_f = root_p / name
            if should_skip(src_f, source):
                continue
            shutil.copy2(src_f, out_dir / name)


def process_dest(dest: Path, origin: str, base: str) -> None:
    for path in dest.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() not in {".html", ".htm", ".xml", ".js", ".css", ".txt", ".json", ".svg"}:
            continue
        # Don't rewrite our just-written aux files after the fact in a second pass
        # except we call this before write_preview_aux, or rewrite then overwrite aux.
        text = path.read_text(encoding="utf-8", errors="surrogateescape")
        original = text
        if path.suffix.lower() in {".html", ".htm"}:
            text = rewrite_html(text, origin, base)
        else:
            for live in LIVE_ORIGINS:
                text = text.replace(live, origin)
            # CSS/JS may still contain root-relative URLs.
            if path.suffix.lower() in {".js", ".css", ".svg", ".xml", ".txt"}:
                text = prefix_root_paths(text, base)
        if text != original:
            path.write_text(text, encoding="utf-8", errors="surrogateescape")
    write_preview_aux(dest, origin, base)


def check_output(dest: Path) -> list[str]:
    problems = []
    robots = (dest / "robots.txt").read_text(encoding="utf-8")
    if "Disallow: /" not in robots or "Sitemap:" in robots:
        problems.append("robots.txt is not disallow-all")
    if (dest / "CNAME").exists():
        problems.append("CNAME leaked into the preview build")
    if (dest / "sitemap.xml").exists():
        problems.append("sitemap.xml should not be in the preview build")
    found_ga = False
    found_live = False
    missing_robots = []
    unprefixed = []
    html_files = list(dest.rglob("*.html"))
    for path in html_files:
        text = path.read_text(encoding="utf-8", errors="replace")
        if "G-D9LSB6NF4L" in text or "googletagmanager.com/gtag/js" in text:
            found_ga = True
        if "businessmoverstechnology.com" in text.lower():
            found_live = True
        if "noindex" not in text.lower():
            missing_robots.append(str(path.relative_to(dest)))
        # Unprefixed root assets in quotes (common live pattern).
        if re.search(r'["\']/assets/', text):
            unprefixed.append(str(path.relative_to(dest)))
    if found_ga:
        problems.append("GA4 measurement ID or gtag.js still present")
    if found_live:
        problems.append("live domain still present in HTML")
    if missing_robots:
        problems.append("missing noindex on: " + ", ".join(missing_robots[:8]))
    if unprefixed:
        problems.append("unprefixed /assets/ URLs on: " + ", ".join(unprefixed[:8]))
    if not (dest / "index.html").exists():
        problems.append("index.html missing")
    if not (dest / "assets" / "style.css").exists():
        problems.append("assets/style.css missing")
    return problems


def normalize_base_origin(base: str, origin: str) -> tuple[str, str]:
    base = "/" + base.strip().strip("/")
    if base == "/":
        raise SystemExit("preview base path must be a unique subpath, not /")
    origin = origin.rstrip("/")
    return base, origin


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", required=True, type=Path)
    p.add_argument("--dest", required=True, type=Path)
    p.add_argument("--base", required=True, help="URL path prefix, e.g. /w-abc123")
    p.add_argument("--origin", required=True, help="Canonical origin+base, e.g. https://ishmail1.github.io/w-abc123")
    args = p.parse_args()
    source = args.source.resolve()
    dest = args.dest.resolve()
    if not source.is_dir():
        print(f"source not found: {source}", file=sys.stderr)
        return 2
    if dest == source or source in dest.parents or dest in source.parents:
        # dest may be a sibling; allow dest not inside source. Block dest==source.
        if dest == source or dest in source.parents:
            print("dest must be a different directory, not the source or a parent of it", file=sys.stderr)
            return 2
    base, origin = normalize_base_origin(args.base, args.origin)
    expected = "https://ishmail1.github.io" + base
    # origin should match host+base; warn but allow other hosts for future Vercel use.
    copy_tree(source, dest)
    process_dest(dest, origin, base)
    problems = check_output(dest)
    if problems:
        print("preview build checks failed:", file=sys.stderr)
        for item in problems:
            print(" -", item, file=sys.stderr)
        return 1
    print(f"preview build ready in {dest}")
    print(f"base={base} origin={origin}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
