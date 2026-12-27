FROM python:3.11-slim

WORKDIR /app

COPY src/web/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/web/app.py .

EXPOSE 8099
CMD ["python", "app.py"]
