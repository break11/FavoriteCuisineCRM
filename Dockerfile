FROM python:3.12-slim

WORKDIR /code

# Устанавливаем pg_isready
RUN apt-get update && apt-get install -y postgresql-client && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /code
RUN pip install --no-cache-dir -r requirements.txt

COPY ./app /code/app
COPY entry_point.sh /entry_point.sh

RUN chmod +x /entry_point.sh

# Копируем Alembic конфиг и папку миграций
COPY alembic.ini /code/alembic.ini
COPY ./alembic /code/alembic

ENTRYPOINT ["/entry_point.sh"]

