# COMPAct: optimisation of planetary gearboxes for robotic actuators (ICRA 2026)
#
# Build:  docker build -t compact:demo .
# Demo:   docker run --rm compact:demo
#         Re-runs the simulation results of the paper (Table I and Fig. 6) with the version of the
#         code of the submission (commit 1ef7605, downloaded and checked while building), then
#         designs the actuators of Table I with the current version. CPU only.
#         Keep the output:  docker run --rm -v "$PWD/out:/out" -e OUTPUT_DIR=/out compact:demo
#         (the folder "out" must be writable for user 1000)
# One design with the current version:
#         docker run --rm compact:demo python actOpt.py --motor U8_Lite --gb_type sspg --gr 6.5
# Tests:  docker run --rm compact:demo python -m pytest -q
FROM python:3.12-slim-bookworm

RUN apt-get -o Acquire::Retries=5 update \
 && apt-get -o Acquire::Retries=5 install -y --no-install-recommends ca-certificates curl git \
 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir --retries 10 --timeout 60 \
      numpy==2.3.5 pandas==2.3.3 matplotlib==3.10.7 requests==2.32.5 python-dotenv==1.2.1 pytest==9.0.1

COPY docker/fetch_paper_version.sh docker/paper_version.sha256 /opt/fetch/
RUN bash /opt/fetch/fetch_paper_version.sh /opt/fetch/paper_version.sha256 /opt/paper

RUN useradd --create-home --uid 1000 demo && mkdir /opt/compact && chown demo /opt/compact
COPY --chown=demo . /opt/compact
WORKDIR /opt/compact
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLCONFIGDIR=/home/demo/.matplotlib
USER demo
CMD ["python", "docker/demo/run_demo.py"]
