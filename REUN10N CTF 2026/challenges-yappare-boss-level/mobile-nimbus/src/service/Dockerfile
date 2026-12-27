FROM python:3.11-slim

WORKDIR /app
COPY gateway.py config.json ./

EXPOSE 8124
CMD ["python", "gateway.py"]
