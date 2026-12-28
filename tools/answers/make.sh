#!/bin/sh
# Makes tests/data/answers.txt.gz again. Needs git, Go, Rust and python3.
#
#   ./make.sh        -v also prints the questions on which the libraries don't agree
set -eu
cd "$(dirname "$0")"
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
git clone -q --depth 1 https://github.com/jmespath/jmespath.py "$dir/python"
git clone -q --depth 1 https://github.com/jmespath-community/python-jmespath "$dir/community"
(cd go && go build -o "$dir/go" .)
(cd rust && nice cargo build --release --quiet --target-dir "${CARGO_TARGET_DIR:-$dir/target}")
rust=${CARGO_TARGET_DIR:-$dir/target}/release/answers
python3 make.py "$dir/go" "$rust" "$dir/python" "$dir/community" ../../tests/data/answers.txt.gz "$@"
