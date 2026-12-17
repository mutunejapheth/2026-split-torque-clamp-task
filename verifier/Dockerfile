FROM ghcr.io/talentrator/dop-desktop:freecad-1.1@sha256:1ca6b6a0ec50bcb9bde404ada88895c3e75a7e8d56bdeed0ccd21be8a9d3674c

COPY verifier/ /tests/
COPY references/gold.py /tests/gold.py

RUN test -s /tests/grade.py && test -s /tests/report.py

RUN mkdir -p /app /tests/hidden && python3 /tests/gold.py \
    && mv /app/part.FCStd /tests/hidden/truth.FCStd \
    && mv /app/scene.FCStd /app/rules.json /tests/hidden/ \
    && rm -rf /app && mkdir -p /app /out

COPY verifier/report.py /tests/report.py
ENTRYPOINT ["python3", "/tests/report.py"]
