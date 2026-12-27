FROM python:3.12-slim
WORKDIR /app
COPY src/ /app/
RUN mkdir -p /srv/sso && python3 /app/gen.py /srv/sso/valid_response.b64
COPY flag.txt /srv/sso/flag
RUN chmod 644 /srv/sso/flag
EXPOSE 8111
CMD ["python3", "/app/app.py"]
