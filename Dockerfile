# OSIS 1.0.0-draft.1 — optional all-in-one check image
FROM node:22-slim AS nodebin

FROM python:3.13-slim

LABEL org.opencontainers.image.source="https://github.com/arvind-subramanian/OSIS-RFC"
LABEL org.opencontainers.image.version="1.0.0-draft.1"
LABEL org.opencontainers.image.title="Open System Intent Specification"
LABEL org.opencontainers.image.description="OSIS 1.0.0-draft.1 reference tools and conformance checks"

COPY --from=nodebin /usr/local/bin/node /usr/local/bin/node

RUN apt-get clean \
    && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* \
    && apt-get update -o Acquire::Languages=none \
    && apt-get install -y --no-install-recommends -o APT::Keep-Downloaded-Packages=false make \
    && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* \
    && node --version

WORKDIR /osis

COPY conformance/requirements.txt conformance/requirements.txt
RUN pip install --no-cache-dir -r conformance/requirements.txt

COPY . .

RUN useradd --create-home --uid 10001 osis \
    && chown -R osis:osis /osis
USER osis

CMD ["make", "check"]
