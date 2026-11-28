CODE = app.py booklab templates static/js
SOURCES = find app.py booklab templates static tests \
	-name '*.py' -o -name '*.js' -o -name '*.html' -o -name '*.css'

.PHONY: dev fmt check lines budget

dev:
	uv run flask --app app run --debug --port 5050

fmt:
	uv run ruff format .
	uv run ruff check --fix .
	biome format --write static

check:
	uv run ruff format --check .
	uv run ruff check .
	biome check static
	uv run pytest -q
	@$(MAKE) --no-print-directory lines budget

lines:
	@$(SOURCES) | xargs wc -l | awk '$$2 != "total" && $$1 > 80 \
		{ print "too long:", $$0; bad = 1 } END { exit bad }'

budget:
	@find $(CODE) -name '*.py' -o -name '*.js' -o -name '*.html' | xargs cat \
		| grep -cvE '^\s*(#|//|$$)' | awk '{ print "code lines:", $$1; exit ($$1 > 700) }'
