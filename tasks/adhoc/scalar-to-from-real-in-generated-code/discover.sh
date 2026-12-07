#!/usr/bin/env bash
# Lists every Scalar(...) / Scalar.from_real(...) construction the sweep rewrites,
# leaving out the keyword constructor and repr, Scalar(coeff_scalar=...).
cd "$(git rev-parse --show-toplevel)" || exit 1
git grep -n -P "\bScalar(\.from_real)?\((?!coeff_scalar=)" -- src tests tools notebooks book examples
