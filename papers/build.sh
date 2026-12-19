#!/bin/bash
# Build PDFs of the paper drafts: markdown -> HTML (pandoc) -> PDF (headless Chromium via Playwright).
cd "$(dirname "$0")/.."
out=preprint/pdf; mkdir -p $out
for p in papers/paper1_scanner_limits papers/paper2_petrie_manufacture papers/paper3_unchartedx_comparison; do
  n=$(basename $p)
  pandoc -f gfm $p.md -s --metadata title="$(head -1 $p.md | sed 's/^# //')" -c preprint/style.css --embed-resources -o $out/$n.html 2>/dev/null \
   || pandoc -f gfm $p.md -s --metadata title="$(head -1 $p.md | sed 's/^# //')" -o $out/$n.html
  node -e "
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const pg=await b.newPage();
await pg.goto('file://'+require('path').resolve('$out/$n.html'));await pg.pdf({path:'$out/$n.pdf',format:'A4',margin:{top:'18mm',bottom:'18mm',left:'16mm',right:'16mm'}});await b.close();})()"
  echo $out/$n.pdf
done
