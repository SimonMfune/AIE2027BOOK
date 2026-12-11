# Project 1 image. Same pattern as Listing 7.4.
# From the repository root:
#   docker build --pull -f projects/pdf-chat/Dockerfile -t pdf-chat .
FROM python:3.12-slim AS build
RUN python -m venv /opt/venv
ENV PATH=/opt/venv/bin:$PATH PIP_DEFAULT_TIMEOUT=120 PIP_RETRIES=10
COPY requirements/ch07_assistant.txt /tmp/requirements.txt
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r /tmp/requirements.txt streamlit==1.68.0 \
 && pip uninstall -y pip

FROM python:3.12-slim
ENV PATH=/opt/venv/bin:$PATH PYTHONUNBUFFERED=1
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/* \
 && useradd --create-home --uid 10001 app \
 && /usr/local/bin/python -m pip uninstall -y pip
COPY --from=build /opt/venv /opt/venv
WORKDIR /app
COPY ch05/listing_05_03.py ch05/listing_05_09.py ch05/
COPY ch06/listing_06_0[5-6].py ch06/
COPY ch08/listing_08_01.py ch08/listing_08_03.py ch08/
COPY projects/pdf-chat/app.py projects/pdf-chat/
COPY projects/pdf-chat/.streamlit projects/pdf-chat/.streamlit
RUN mkdir -p projects/pdf-chat/static/uploads && chown -R app projects/pdf-chat/static
USER app
EXPOSE 8501
CMD ["streamlit", "run", "projects/pdf-chat/app.py", "--server.address=0.0.0.0", \
     "--server.port=8501"]
