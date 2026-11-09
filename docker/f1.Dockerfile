FROM python@sha256:31feac62e3aa66d2cdddb4e1f80f839d8f14ad02b98b77e7eee90df6dc65f0c5
# java/ comes from the cached official maven:3.9.9-eclipse-temurin-17 image.
COPY java/ /opt/java/openjdk/
ENV JAVA_HOME=/opt/java/openjdk
ENV PATH=/opt/java/openjdk/bin:$PATH
WORKDIR /app
COPY requirements-bigdata.lock build-tools.lock ./
RUN --mount=type=bind,source=deps,target=/deps \
    python -m pip install --no-cache-dir --no-index --find-links=/deps --require-hashes --no-deps -r build-tools.lock && \
    python -m pip install --no-cache-dir --no-index --find-links=/deps --require-hashes --no-build-isolation -r requirements-bigdata.lock && \
    python -m pip check && java -version
COPY scripts/ ./scripts/
ENTRYPOINT ["python", "-m", "scripts.spark_f1"]
