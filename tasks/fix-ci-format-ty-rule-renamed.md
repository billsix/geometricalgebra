# CI's format job fails: ty 0.0.107 renamed the rule the generator suppresses

**Status:** in progress (overnight batch, branch `overnight-2026-12-01`)
**Priority:** 2
**Difficulty:** 2
**Created:** 2026-12-01 (William Emerison Six <billsix@gmail.com>: "when I push to github … it complains that the format
check failed")

## BLUF

The GitHub Actions `format` job (`make check-format MINIMAL_IMAGE=1`) failed on the last three pushes to `master`. Done =
the cause found, the format gate clean in a freshly built lean image, and the fix committed.
