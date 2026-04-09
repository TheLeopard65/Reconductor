.PHONY: build run clean test shell help

build:
	@echo "Building the Reconductor Docker Image"
	docker build -t reconductor:latest .

run:
	@echo "Running Reconductor Tool (Help Menu)"
	docker run --rm -v $(shell pwd)/output:/app/output reconductor:latest -h

test: build
	@echo "Testing reconductor with scanme.nmap.org"
	docker run --rm -v $(shell pwd)/output:/app/output reconductor:latest -d scanme.nmap.org --crtsh --bruteforce --merge

shell: build
	@echo "Starting an Interactive Shell for You <3"
	docker run -it --rm -v $(shell pwd)/output:/app/output reconductor:latest /bin/bash

clean:
	@echo "Cleaning output directory..."
	@rm -rf ./output/* 2>/dev/null || true

help:
	@echo "Reconductor - Docker commands Help Menu:"
	@echo "  make build   - to build a docker image"
	@echo "  make test    - test with scanme.nmap.org"
	@echo "  make shell   - get shell inside container"
	@echo "  make clean   - remove output/ dir contents"
