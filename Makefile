.PHONY: run cli logs install service status setup

VENV = venv/bin/python

run:
	$(VENV) main.py

cli:
	$(VENV) cli.py

cli msg="":
	$(VENV) cli.py "$(msg)"

logs:
	journalctl -u jarvis-core -f

setup:
	@[ -f .env ] || cp .env.example .env && echo ".env criado — preencha as variáveis"
	@[ -f config/machines.json ] || cp config/machines.example.json config/machines.json && echo "config/machines.json criado — preencha as URLs"
	@[ -f config/pc_default.json ] || cp config/pc_default.example.json config/pc_default.json && echo "config/pc_default.json criado"

install: setup
	python3 -m venv venv
	venv/bin/pip install --upgrade pip
	venv/bin/pip install -r requirements.txt

service:
	sudo systemctl restart jarvis-core

status:
	sudo systemctl status jarvis-core
