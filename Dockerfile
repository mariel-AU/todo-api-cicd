FROM python:3.12-slim
WORKDIR /code
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
ARG APP_VERSION=local
ENV APP_VERSION=$APP_VERSION PORT=8000
USER nobody
# One worker, because the tasks are kept in that worker's memory.
CMD ["sh", "-c", "exec gunicorn --workers 1 --threads 4 --bind 0.0.0.0:$PORT app.main:app"]
