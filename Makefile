CURRENT_VERSION=$(shell git-release-tag show)

.PHONY: build upload-dist clean test fmt

build:
	rm -rf dist/*
	uv build

upload-dist: build
	uv run twine upload dist/*

uv.lock: pyproject.toml
	uv lock

clean:
	rm -rf target dist build .venv
	find . -name \*.pyc | xargs rm

test:
	uv run pytest

fmt:
	uv run black src tests
