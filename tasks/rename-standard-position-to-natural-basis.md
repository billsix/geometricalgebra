# Rename "standard position" to the natural basis, everywhere

Done on 2026-12-26.

What the project had called "standard position" was renamed for the natural basis, in
every tracked file, archived tasks included: `gacalc.standardposition` became
`gacalc.naturalbasis`, the `_sp` / `SP` suffix became `_nb` / `NB`, the figures `sp1` to
`sp5` became `nb1` to `nb5`, and task and reference file names followed. No aliases were
kept under the old names, a breaking change recorded in `CHANGELOG.md`. The two terms
were not synonyms, so sentences about placement were reworded to say which vector lies
along `e_1`. A script did the files, identifiers and set phrases, a list of hand-written
edits the rest.

Decisions (William Emerison Six <billsix@gmail.com>, 2026-12-26, taking the agent's
recommendations): the code names changed too; the dated reviews under `tasks/review/`
and the released `CHANGELOG.md` entries kept the old names.
