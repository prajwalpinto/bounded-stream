FROM python:3.9-slim

WORKDIR /app
COPY compute.py /app/compute.py

RUN chmod +x /app/compute.py

ENTRYPOINT ["python", "/app/compute.py"]