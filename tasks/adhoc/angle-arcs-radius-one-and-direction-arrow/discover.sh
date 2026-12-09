#!/usr/bin/env bash
# Every place in the figure code that draws, or may draw, an angle arc. Run from the
# repository root; writes the hits to data/arc-call-sites.txt.
cd "$(git rev-parse --show-toplevel)" || exit 1
git grep -n -E 'angle_mark\(|wedge\(|epix\.arc|ellipse|turn=' -- \
  src/gacalc/epixscene book/figures/epix \
  >tasks/adhoc/angle-arcs-radius-one-and-direction-arrow/data/arc-call-sites.txt
