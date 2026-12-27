FROM python:3.12-slim

WORKDIR /app
COPY src/ /app/
RUN mkdir -p /opt/flowbench
COPY flag.txt /opt/flowbench/flag
RUN chmod 644 /opt/flowbench/flag
EXPOSE 8107
CMD ["python3", "/app/app.py"]
