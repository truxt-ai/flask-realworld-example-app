FROM python:3.14-slim@sha256:ce40764625a4ff50df3548277632e7f96c4e77fe75fa848aae9885476e7df5a4

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements/prod.lock.txt requirements/prod.lock.txt
RUN python -m pip install --no-cache-dir --disable-pip-version-check \
    -r requirements/prod.lock.txt

COPY . .

RUN useradd --create-home --uid 10001 conduit && chown -R conduit:conduit /app
USER conduit

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "autoapp:app"]
