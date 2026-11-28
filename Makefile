PYTHON_CODE = app.py api.py queue_api.py tutor_api.py booklab
WEB_CODE = web/src
SOURCES = find app.py api.py queue_api.py tutor_api.py booklab tests web/src web/*.ts \
	-name '*.py' -o -name '*.ts' -o -name '*.tsx' -o -name '*.css'

.PHONY: install db db-stop dev dev-api dev-web build start fmt check lines budget

install:
	uv sync
	cd web && npm install

db:
	docker compose up -d --wait

db-stop:
	docker compose down

dev:
	@$(MAKE) --no-print-directory -j2 dev-api dev-web

dev-api:
	uv run flask --app app run --debug --port 5050

dev-web:
	cd web && npm run dev

build:
	cd web && npm run build

start: build
	uv run flask --app app run --port 5050

fmt:
	uv run ruff format .
	uv run ruff check --fix .
	cd web && npm run fmt

check:
	uv run ruff format --check .
	uv run ruff check .
	uv run pytest -q
	cd web && npm run check
	@$(MAKE) --no-print-directory lines budget

lines:
	@$(SOURCES) | xargs wc -l | awk '$$2 != "total" && $$1 > 80 \
		{ print "too long:", $$0; bad = 1 } END { exit bad }'

budget:
	@find $(PYTHON_CODE) $(WEB_CODE) -name '*.py' -o -name '*.ts' -o -name '*.tsx' \
		| grep -v '\.test\.ts' | xargs cat | grep -cvE '^\s*(#|//|$$)' \
		| awk '{ print "code lines:", $$1; exit ($$1 > 2700) }'
