DOCKER_COMPOSE = docker compose
APP_CONTAINER = beauty


.PHONY: run
run:
	make build
	make up

.PHONY: build
build:
	$(DOCKER_COMPOSE) build

.PHONY: up
up:
	$(DOCKER_COMPOSE) up -d

.PHONY: down
down:
	$(DOCKER_COMPOSE) down

.PHONY: restart
restart:
	$(DOCKER_COMPOSE) restart

.PHONY: clean
clean:
	$(DOCKER_COMPOSE) down -v --rmi local --remove-orphans

.PHONY: clean-resources
clean-resources:
	docker buildx prune -af
	docker image prune -af
	docker container prune -f