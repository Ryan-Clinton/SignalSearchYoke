# The searches run again in a container (docs/reproducing-results.md, "In a container").
# Two environments: the core one (requirements.txt with docs/environments/core-windows.txt as
# constraints, as .github/workflows/reproduce.yml installs it) and turboSETI 2.3.2's own, the
# freeze of the environment that made the records installed as it is (it does not resolve), checked
# against seti.py's TURBOSETI_VERSION and TURBOSETI_PINS. BLISS is not in it: it needs a GPU toolkit.
#
#   docker build -f docker/Dockerfile -t signalsearchyoke .
FROM python:3.12-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends git curl ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && git config --system core.autocrlf true \
 && git config --system core.filemode false \
 && git config --system --add safe.directory /opt/ssy

ENV PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1 PYTHONNOUSERSITE=1

# The environments first, so a change of code does not rebuild them.
COPY requirements.txt /tmp/env/requirements.txt
COPY docs/environments/core-windows.txt docs/environments/turboseti-windows.txt /tmp/env/
RUN python -m venv /opt/venv/core \
 && /opt/venv/core/bin/python -m pip install -r /tmp/env/requirements.txt -c /tmp/env/core-windows.txt \
 && python -m venv /opt/venv/turboseti \
 && /opt/venv/turboseti/bin/python -m pip install --no-deps -r /tmp/env/turboseti-windows.txt \
 && /opt/venv/turboseti/bin/python -I -c "import turbo_seti, setigen, blimpy"

ENV PATH=/opt/venv/core/bin:$PATH \
    SSY_TURBOSETI_PYTHON=/opt/venv/turboseti/bin/python \
    SSY_DATA=/data \
    SSY_PACKAGE_DIR=/package \
    SSY_VERSION=1.13

WORKDIR /opt/ssy
COPY . /opt/ssy
RUN sed -i 's/\r$//' docker/entry.sh && chmod +x docker/entry.sh \
 && docker/entry.sh versions \
 && python -c "import pipelines; print('pickles.py', pipelines.pickles_source()[1])"

ENTRYPOINT ["/opt/ssy/docker/entry.sh"]
CMD ["check"]
