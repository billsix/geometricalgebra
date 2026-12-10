#!/bin/bash
# Every 2D figure: each function or prebuilt figure file that opens a 2D scene.
# Worklog: data/scenes.txt (file:line:call).
cd "$(git rev-parse --show-toplevel)" || exit 1
git grep -n -E "unit_circle_scene\(|scene_2d\(|paper_scene\(|line_scene\.|graph_paper_scene\(|venn_scene|epix\.figure\(" \
  -- src/gacalc/epixscene/figures book/figures/epix \
  > tasks/adhoc/figures-draw-both-graph-papers/data/scenes.txt
wc -l < tasks/adhoc/figures-draw-both-graph-papers/data/scenes.txt
