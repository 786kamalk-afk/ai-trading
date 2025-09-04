FROM python:3.10-slim

WORKDIR /app
COPY . /app
RUN python -m pip install --upgrade pip &&         if [ -f requirements.txt ]; then pip install -r requirements.txt; fi

CMD ["bash", "-c", "pytest -q || tail -f /dev/null"]  # default: run tests then keep container alive for debugging
