FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1
WORKDIR /app

COPY requirements-core.txt .
RUN pip install --no-cache-dir -r requirements-core.txt

COPY turing_sim/__init__.py ./turing_sim/__init__.py
COPY turing_sim/cli.py ./turing_sim/cli.py
COPY turing_sim/web_main.py ./turing_sim/web_main.py
COPY turing_sim/core ./turing_sim/core
COPY turing_sim/database ./turing_sim/database
COPY turing_sim/api ./turing_sim/api
COPY turing_sim/web ./turing_sim/web
COPY examples ./examples
COPY tests ./tests
COPY pyproject.toml .

ENTRYPOINT ["python", "-m", "turing_sim.cli"]
CMD ["--help"]
