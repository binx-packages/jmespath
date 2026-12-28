# Contributing to jmespath

Thanks for helping! jmespath is BinX's package for asking JSON a question, in the language of jmespath.org.

## Reporting a problem or an idea

Questions and open-ended ideas go to the [discussions board](https://github.com/orgs/binx-lang/discussions), shared by every BinX repository. For a bug or a concrete change, use the issue forms: they ask for what's needed to act on it (the document, the expression, what you expected, `binx --version`). Search the issues first; it may already be there. A security problem (an expression that takes endless time or memory, a crash, an error that shows what's in a document) goes to GitHub's private [Report a vulnerability](https://github.com/binx-packages/jmespath/security/advisories/new) form, never a public issue.

## Pull requests

Every change comes with a test, and `./test.sh` passes: it runs the tests and requires every line of the package to run. Format with `binx fmt`, and say what changed in the README.

- **The specification decides**: jmespath.org first, then JMESPath Community for its additions. When the libraries of Go, Rust and Python differ, say in the test which of them does what.
- An edge goes into `tests/data/edges`, one line with its answer.
- A change to `searching/` or `functions/` also runs `binx test tests/random_test.bx --seeds 100`: a list must answer as each item by itself. And `tools/community.bx`, with a clone of the community's suite.
- What a function does with a text or a list counts as work, *before* it's done (`Env.spend`). `tests/limits_test.bx` has a line for each function.
- An error never says a value of the document.
- A change that touches speed comes with the numbers of `bench/run.sh` before and after.
- Reading and writing JSON itself belongs in [jsonvalue](https://github.com/binx-packages/jsonvalue).

For anything bigger than a fix, open an issue first. One pull request per change.

Everything else (how to behave, what makes a good change) is in the [BinX contributing guide](https://github.com/binx-lang/compiler/blob/main/CONTRIBUTING.md).

## License of contributions

This repository is licensed under the [Apache License, Version 2.0](LICENSE). By sending a pull request, you agree that your contribution is licensed the same way (section 5 of the license), including its patent grant. Only send code you wrote yourself, or code whose license allows it.
