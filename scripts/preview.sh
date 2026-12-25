#!/usr/bin/env bash
# Render README.md and OPTIONS.md with GitHub's own markdown API (needs `gh`),
# then open them in the browser. Toggle your OS light/dark mode to see both themes.
set -euo pipefail
cd "$(dirname "$0")/.."

for f in README OPTIONS; do
  body=$(gh api -X POST /markdown -f text="$(cat "$f.md")" -f mode=gfm -f context=backlnd/backlnd |
    # the snake only exists after the workflow runs, so preview with the upstream demo
    sed 's#backlnd/backlnd/output/snake-dark.svg#Platane/snk/output/github-contribution-grid-snake-dark.svg#g;
         s#backlnd/backlnd/output/snake-light.svg#Platane/snk/output/github-contribution-grid-snake.svg#g')
  cat > "preview-$f.html" <<EOF
<!doctype html><html><head><meta charset="utf-8"><title>Preview · $f</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/github-markdown-css/5.8.1/github-markdown.min.css">
<style>body{margin:0;background:#fff}@media(prefers-color-scheme:dark){body{background:#0d1117}}
.markdown-body{box-sizing:border-box;max-width:1012px;margin:0 auto;padding:40px 24px}</style></head>
<body><article class="markdown-body">$body</article></body></html>
EOF
done

[[ "${1:-}" == "--no-open" ]] || open preview-README.html preview-OPTIONS.html
