#!/usr/bin/env bash
# Regenerate the worklog for tasks/function-notation-general-input-x.md.
#
# Lists, outside Python code, every place a function is written, by the kind of
# notation used.  In notebooks only Markdown lines (a leading "# ") are searched.
# The line numbers are a snapshot; match on content when editing.
cd "$(git rev-parse --show-toplevel)" || exit 1

pages() { git grep -nE "$1" -- 'book/docs/*.rst' 'book/docs/*.dot'; }
prose() { git grep -nE "^# .*($1)" -- 'notebooks/*.py'; }
docs() { git grep -nE "$1" -- 'tasks/reference/*.md' CLAUDE.md README.md; }
figures() { git grep -nE "$1" -- 'book/figures/epix/*.py' 'src/gacalc/epixscene/*.py'; }
section() {
  printf '\n== %s\n' "$1"
  shift
  "$@"
}

E='\\vec\{\\mathbf\{e\}\}'
section 'destructured argument, pages' pages "[A-Za-z}](_[A-Za-z0-9])?\([^()]*${E}_[0-9in] *([+)]|\\\\dots)|\\\\mapsto"
section 'destructured argument, notebook prose' prose "\\b[fgFTSRpP](_[A-Za-z0-9{}]+)?\([^()]*${E}"
section 'destructured argument, reference docs' docs '\b[fgFTSRP]\([^()]*e_[0-9i]|`e_i ↦'
section 'S_m and T_b, pages' pages '\bS_m|\bT_b'
section 'S_m and T_b, notebook prose' prose '\bS_\{?m|\bT_\{?b'
section 'R_from^to, pages' pages 'R_\{\\vec'
section 'R_from^to, notebook prose' prose 'R_\{\\vec'
section 'P_b, pages' pages 'P_\{\\vec'
section 'r( ; ), pages' pages '(\\vec\{\\mathbf\{r\}\}|[^a-z{]r)\\?(big)?\([^()]*;'
section 'r( ; ), notebook prose' prose '(\\vec\{\\mathbf\{r\}\}|[^a-z{]r)\([^()]*;'
section 'r( ; ), reference docs' docs '\br\([^()]*;'
section 'r( ; ), figures' figures '\br\}?\}?\([^()]*;'
section 'proj_ rej_ ref_, pages' pages 'operatorname\{(proj|rej|ref)\}_'
section 'proj_ rej_ ref_, notebook prose' prose 'operatorname\{(proj|rej|ref)\}_'
section 'proj_ rej_ ref_, reference docs' docs '\b(proj|rej|ref)_\{?[a-zB]'
section 'proj_ rej_ ref_, figures' figures '(proj|rej|ref)\}?_'
section 'bare f(x), pages' pages '\b[fp]\(x\)'
section 'bare x or y as a coordinate number, pages' pages '(^|[^\\{a-z_])[xy] \* \\vec|:math:`\(?x(, y\))?`|:math:`y`|\(x \+ y \*'
exit 0
