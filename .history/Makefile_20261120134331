up:      ; docker compose up -d
down:    ; docker compose down
test:    ; uv run pytest
lint:    ; uv run ruff check . && uv run ruff format --check .


.PHONY: ingest
ingest:
	uv run data/injest.py

.PHONY: validate_data
validate_data:
	uv run data/validate_data.py

.PHONY: calendar_test
calendar_test:
	uv run data/calendar.py

.PHONY: add_week
add_week:
	uv run data/add_week.py


.PHONY: timesplit
timesplit:
	uv run data/timesplit.py

.PHONY: subset
subset:
	uv run data/subset.py


.PHONY: catalogue
catalogue:
	uv run data/catalogue.py

.PHONY: data
data:
	uv run data/injest.py
	uv run data/validate_data.py
	uv run data/add_week.py
	uv run data/subset.py
	uv run data/catalogue.py


#   data:
#       uv run python -m data.ingest
#       uv run python -m data.validate
#       uv run python -m data.subset --n-customers 300000 --seed 42
#       uv run python -m data.catalogue




#download the datasets used
COMPETITION = h-and-m-personalized-fashion-recommendations
RAW_DIR = data/raw
FILES = transactions_train.csv customers.csv articles.csv

.PHONY: download-data

download-data:
	mkdir -p $(RAW_DIR)
	for file in $(FILES); do \
		uv run kaggle competitions download -c $(COMPETITION) -f $$file -p $(RAW_DIR); \
	done
