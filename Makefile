# Builds our base python image for backend
.PHONY: build-base
build-base:
	docker build -f docker/Dockerfile.base -t hokiesend-backend:latest .

# Builds up all services
.PHONY: backend-up
backend-up:
	docker compose up -d 

# Removes all services
.PHONY: down
down:
	docker compose down