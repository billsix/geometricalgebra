# `frame-qr-2d` says when `Q` is a rotation and when it also flips

**Status:** done 2027-01-02 (go-ahead: William Emerison Six <billsix@gmail.com>,
2027-01-02)

**Commit:** `17935fe5`

`notebooks/frame-qr-2d.py` called the `Q` of its QR factoring a rotation. That holds for
a counterclockwise frame only. For a clockwise one the wedge of `Q`'s two columns is
`-1 * e_12`, so `Q` is a rotation and a flip. The notebook now states the condition and
shows the wedge for both: the frame of its figures gives `+1`, and the same two vectors
exchanged give `-1`.

The cause is that `Q`'s second column is the unit vector of the second frame vector's
rejection from the first, which points clockwise of the first column when the frame is
clockwise. `notebooks/everything-in-2d.py` avoids it: its `Q` is the rotation from `e_1`
to `a`, and the sign stays in the corner of `R`.

## Decision

The notebook states the condition and `Q` is built as before (William Emerison Six
<billsix@gmail.com>, 2027-01-02).
