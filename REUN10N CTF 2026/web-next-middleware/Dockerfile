FROM python:3.12-slim
WORKDIR /app
COPY src/ /app/
RUN mkdir -p /srv/atlas
COPY flag.txt /srv/atlas/flag
RUN chmod 644 /srv/atlas/flag
EXPOSE 8108
CMD ["python3", "/app/app.py"]
