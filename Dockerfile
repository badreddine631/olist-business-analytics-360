FROM python:3.12.14-slim-bookworm@sha256:392307d22300de8b5986851a12d9176dfc0fc073e65bf6523ebd7dcbeb23564e
WORKDIR /opt/olist
COPY requirements-phase03.txt ./
RUN pip install --no-cache-dir -r requirements-phase03.txt
COPY scripts/phase03/ scripts/phase03/
COPY database/ database/
COPY config/phase03.json config/phase03.json
COPY docs/phase02/contracts/objects.json docs/phase02/contracts/source_columns.csv docs/phase02/contracts/
COPY reports/phase01/source_manifest.csv reports/phase01/source_manifest.csv
RUN useradd --system --uid 10001 --create-home olist && mkdir /work && chown 10001:10001 /work
USER 10001
ENTRYPOINT ["python", "-m", "scripts.phase03"]
