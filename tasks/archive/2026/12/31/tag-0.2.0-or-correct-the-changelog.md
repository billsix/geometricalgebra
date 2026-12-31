# The tag `v0.2.0`, and what the changelog says about tags

**Done:** 2026-12-31, when the tag was found in the repository. Asked for by William
Emerison Six <billsix@gmail.com>, 2026-12-26.

**Source:** `tasks/review/2026/12/26/repo-review.md` §8.3 F9

PyPI had 0.2.0 and the repository had no tag for it, while `CHANGELOG.md` said that
versions match the `git` tags.

- **`v0.2.0` is on `290db534`,** the commit where `pyproject.toml` first says 0.2.0. The
  maintainer made the tag. Whether it is pushed to both remotes was not checked, since
  the container cannot reach them.
- **There is no `v0.1.1` tag** (William Emerison Six <billsix@gmail.com>, 2026-12-27): a
  new `v*` tag would start `lean.yml` on a November commit for no gain. The changelog
  names the three tags without a `v`: `0.0.2`, `0.0.3` and `0.1.1`.
- **`[0.3.0]` is dated 2026-12-24** in `CHANGELOG.md`, the date of its tag; it said
  2026-12-25 (same decision).
