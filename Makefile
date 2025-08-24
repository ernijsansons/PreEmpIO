.PHONY: help install test run lint fmt clean docker-build docker-run setup-db migrate

# Default target
help:
	@echo "Available commands:"
	@echo "  make install      - Install all dependencies"
	@echo "  make test         - Run tests with coverage"
	@echo "  make run          - Run domain radar with default settings"
	@echo "  make run-elite    - Run with maximum domain generation"
	@echo "  make lint         - Run code linters"
	@echo "  make fmt          - Format code"
	@echo "  make clean        - Clean cache and temporary files"
	@echo "  make setup-db     - Initialize database"
	@echo "  make migrate      - Run database migrations"

install:
	python -m pip install --upgrade pip
	pip install -r requirements.txt
	playwright install chromium

test:
	pytest tests/ -v --cov=src --cov-report=html --cov-report=term-missing

run:
	python -m src.main \
		--seeds "artificial intelligence, quantum computing, sustainable tech" \
		--tlds .com .ai .io .dev .tech .app .cloud .xyz \
		--max-names 100 \
		--top-trends 10

run-elite:
	python -m src.main \
		--seeds "ai agents, autonomous systems, brain computer interface, synthetic biology, quantum ml, web3 gaming, carbon removal, fusion energy, space manufacturing, longevity tech" \
		--tlds .com .ai .io .dev .tech .app .cloud .xyz .co .me .gg .so .sh .run .systems .network .digital .online .solutions .ventures .capital .holdings .group \
		--max-names 10000 \
		--top-trends 50 \
		--enable-auto-purchase \
		--score-threshold 0.85

run-monitor:
	python -m src.monitor --interval 3600 --alert-threshold 0.9

lint:
	ruff check src/ tests/
	mypy src/ --ignore-missing-imports
	black --check src/ tests/

fmt:
	black src/ tests/
	ruff check --fix src/ tests/

clean:
	find . -type f -name '*.pyc' -delete
	find . -type d -name '__pycache__' -delete
	rm -rf .pytest_cache .coverage htmlcov/
	rm -rf cache/* logs/*.log output/*.csv output/*.json

setup-db:
	python -m src.database.setup

migrate:
	alembic upgrade head

docker-build:
	docker build -t domain-radar:latest .

docker-run:
	docker run --env-file .env -v $(PWD)/output:/app/output domain-radar:latest

# Development helpers
dev-server:
	python -m src.api.server --reload

dev-ui:
	streamlit run src/ui/dashboard.py

# Production deployment
deploy-aws:
	aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin $(ECR_REPO)
	docker tag domain-radar:latest $(ECR_REPO):latest
	docker push $(ECR_REPO):latest

deploy-k8s:
	kubectl apply -f k8s/

# Backup and maintenance
backup-db:
	pg_dump $(DATABASE_URL) > backups/domain_radar_$(shell date +%Y%m%d_%H%M%S).sql

restore-db:
	psql $(DATABASE_URL) < $(BACKUP_FILE)

# Performance testing
benchmark:
	python -m src.benchmark --domains 10000 --concurrent 100