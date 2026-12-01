# Bump `EPIX_COMMIT` to the newest epix-mirror

**Status:** proposed — needs go-ahead
**Priority:** 6
**Difficulty:** 2
**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>: "make a task in geometricalgebra and
Programming3DComputerGraphics to update to newest epix-mirror")

## BLUF

The Dockerfile pins github.com/billsix/epix-mirror at `5f7a8c2` (2026-11-19). The newest master known here is `16033e4`
(2026-11-27), six commits later. Done = `EPIX_COMMIT` moved to the newest master, the image rebuilt, the book's figures
rendered the same as before, the notebook type gate green, and github.com/billsix/Programming3DComputerGraphics bumped to
the same commit (its `tasks/bump-epix-mirror-to-newest.md`; its `CLAUDE.md` says the two pins move together).

## Context

- The pin: `Dockerfile`, `ARG EPIX_COMMIT` (the one place). It feeds `entrypoint/install-epix.sh` (the full build) and
  `entrypoint/install-epix-stubs.sh` (the lean image's type stubs). Pin history and what each feature needs:
  `tasks/reference/book-and-docs-pipeline.md` ("ePiX figures"); `CLAUDE.md`'s "or later" notes (`275adef…`, `797b944…`)
  still hold.
- **What the six commits change** (read from the local checkout of epix-mirror, 2026-12-01):
  `6626442` applies the 2026-11-06 naming and scope rules to epix-mirror: 38 one-caller helpers nested (34 in its
  notebooks, 2 in `python/epix/render.py`, 2 in `tools/one_process_check.py`), `fit_bounds`' size inlined. Its message
  says behaviour is unchanged (its byte-identity harness passes the same 79 notebooks, `one_process_check` 80/80). The
  rest are task commits and an entrypoint tidy (`1ac107a`). No public `epix` API changed.
- **Newest is unverified.** The sandbox could not reach either remote (`git ls-remote` refused, 2026-12-01), so a newer
  master may exist. Step 1 checks.

## Plan

1. [ ] Find the newest master: `git -C <epix-mirror checkout> fetch github && git log -1 github/master`, or
   `git ls-remote github refs/heads/master`. If it is past `16033e4`, read the new commits for API or rendering changes
   and note them here.
2. [ ] Before bumping, keep the current figures as the oracle: copy `book/docs/_static/epix/` (after a `make docs` on the
   old image) to a scratch folder.
3. [ ] Set `ARG EPIX_COMMIT` to the new commit; `make image` (nested; the ePiX layer and everything below rebuild).
4. [ ] `make docs`; compare the new `_static/epix/*.png` with the oracle (byte-identical expected for a behaviour-free
   bump; any difference is looked at and explained here). `make check-notebooks`, `make test`.
5. [ ] Record the new pin and date in `tasks/reference/book-and-docs-pipeline.md`. Bump Programming3DComputerGraphics to
   the same commit (its task).

## Open questions

None.
