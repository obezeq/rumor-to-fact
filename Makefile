.PHONY: setup lint format typecheck test check run judge grade report evidence

setup:  ## Install the project and its development tools
	uv sync

lint:  ## Check style and formatting without changing files
	uv run ruff check .
	uv run ruff format --check .

format:  ## Format the code and apply safe lint fixes
	uv run ruff format .
	uv run ruff check --fix .

typecheck:  ## Type-check the package
	uv run mypy src

test:  ## Run the test suite (single process, no network)
	uv run pytest -q

check: lint typecheck test  ## Run every quality gate

run:  ## Send the cases to the evaluated models (calls the OpenRouter API)
	uv run rtf run

judge:  ## Grade the answers with the judge model (calls the OpenRouter API)
	uv run rtf judge

grade:  ## Grade the answers by hand, blind to the model
	uv run rtf grade

report:  ## Regenerate the README tables from the data
	uv run rtf report

evidence:  ## Summarise every run into docs/evidence
	uv run rtf evidence
