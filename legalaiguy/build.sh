#!/bin/sh
# Assembles one self-contained prompt per blueprint into assembled/<BLUEPRINT>.md. Run after editing any source file.
cd "$(dirname "$0")"
spine() { awk -v want="$1" '
  /^## P-/ { p = ($2 == want) } 
  /^## Screenshots/ || /^## Never on a page/ { p = 0 }
  p { print }' irys-spine.md; }
tail_spine() { awk '/^## Screenshots/ { p = 1 } p { print }' irys-spine.md; }
pick_table() { awk '/^## How one is picked/ { p = 1 } /^## P-/ { p = 0 } p { print }' irys-spine.md; }
for bp in DOC TASK SETUP QUESTION; do
  out="assembled/$bp.md"
  {
    echo "# legalaiguy prompt pack: $bp"
    echo
    echo "One paste for a cheap model. Run the stages in order; each stage's output is the next stage's input."
    echo "Stage order: $( [ "$bp" = QUESTION ] && echo "RESEARCH, GATE, DEMO, WRITE, REVIEW, then REVISE and REVIEW once more on a FIX" || echo "LOOKUP, GATE, DEMO (leaders only), WRITE, REVIEW, then REVISE and REVIEW once more on a FIX" ). Then one line in the ledger."
    echo "DEMO runs only where a browser signed in to the Irys test account is open; otherwise it returns blocked and WRITE goes on without it."
    echo "At the top of each call say which stage you want, and paste that stage's input after this pack."
    echo; echo "---"; echo
    cat 00-common.md
    echo; echo "---"; echo
    cat "blueprints/$bp.md"
    echo; echo "---"; echo
    if [ "$bp" = QUESTION ]; then cat prompts/11-research.md; else cat prompts/10-lookup.md; fi
    echo; echo "---"; echo
    cat prompts/20-gate.md
    echo; echo "---"; echo
    cat prompts/25-demo.md
    echo; echo "---"; echo
    cat prompts/30-write.md
    echo; echo "---"; echo
    cat prompts/40-review.md
    echo; echo "---"; echo
    cat prompts/45-revise.md
    echo; echo "---"; echo
    echo "# Irys paragraphs this blueprint may paste"
    echo
    pick_table
    case $bp in
      DOC) spine P-DRAFT ;;
      TASK|QUESTION) spine P-DRAFT; spine P-REVIEW; spine P-RESEARCH; spine P-STACK ;;
      SETUP) spine P-INTAKE; spine P-SIGN ;;
    esac
    tail_spine
  } > "$out"
done
wc -w assembled/*.md
