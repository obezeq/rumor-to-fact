# Tests

Every Spanish string in this folder is a synthetic fixture written to exercise the tooling
(encodings, CSV quoting, prompt delimiters). None of it is a test case, a criterion, a grade
or an answer of the project's dataset, and none of it is about the phenomenon the project
evaluates.

The suite never touches the network and never reads the real `.env`: `conftest.py` blanks the
API key and blocks socket connections for every test.
