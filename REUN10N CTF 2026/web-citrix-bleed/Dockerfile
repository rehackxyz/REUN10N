FROM python:3.12-slim
WORKDIR /app
COPY src/ /app/
RUN mkdir -p /nsconfig
COPY flag.txt /nsconfig/flag
RUN chmod 644 /nsconfig/flag
EXPOSE 8110
CMD ["python3", "/app/app.py"]
