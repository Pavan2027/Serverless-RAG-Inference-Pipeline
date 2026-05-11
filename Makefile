.PHONY: setup ingest build deploy invoke ui clean

setup:
	pip install -r requirements-dev.txt
	cd ui && pip install -r requirements.txt

ingest:
	python scripts/ingest.py

build:
	sam build

deploy:
	sam deploy --guided

invoke:
	sam local invoke ChatFunction --event events/event.json

test-local:
	python scripts/test_local.py

ui:
	cd ui && streamlit run app.py

clean:
	rm -rf .aws-sam/
	rm -rf __pycache__/
	rm -rf src/__pycache__/
	rm -rf scripts/__pycache__/
	rm -rf /tmp/faiss_index*
