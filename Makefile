# override: make up WORKERS=4
WORKERS ?= 2
SUBMIT = docker compose exec spark-master /opt/spark/bin/spark-submit --master spark://spark-master:7077

.DEFAULT_GOAL := help
.PHONY: help build up down clean ps logs test submit

help:
	@echo "make up [WORKERS=n]    start kafka + spark"
	@echo "make down              stop everything"
	@echo "make clean             stop and remove volumes"
	@echo "make ps                show containers"
	@echo "make logs              follow logs"
	@echo "make test              end-to-end smoke test"
	@echo "make submit APP=x.py   run a spark job from app/"

build:
	docker compose build

up:
	docker compose up -d --scale spark-worker=$(WORKERS)

down:
	docker compose down

clean:
	docker compose down -v

ps:
	docker compose ps -a

logs:
	docker compose logs -f

test:
	$(SUBMIT) /app/smoke_test.py

submit:
	@test -n "$(APP)" || (echo "usage: make submit APP=job.py" && exit 1)
	$(SUBMIT) /app/$(APP)
