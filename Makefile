PYTHON ?= python

install:
	$(PYTHON) -m pip install -r requirements.txt

pipeline:
	$(PYTHON) -m src.pipeline

analysis:
	$(PYTHON) -m src.analysis

run: pipeline analysis

notebook:
	jupyter notebook notebooks/01_data_collection.ipynb

clean:
	@echo Cleaning Python caches and notebook checkpoints
	@for /d /r . %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d"
