FROM python:3.12-slim

ARG ANSIBLE_CORE_VERSION=2.20.11
RUN python -m pip install --no-cache-dir "ansible-core==${ANSIBLE_CORE_VERSION}" requests \
    && ansible-galaxy collection install community.docker
WORKDIR /work
