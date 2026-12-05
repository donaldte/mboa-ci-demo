# L'image de la boutique : petite, sans root, avec un contrôle de santé.
FROM python:3.15-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

# Les dépendances d'abord : cette couche reste en cache tant que requirements.txt ne change pas.
COPY requirements.txt .
RUN pip install --no-cache-dir --disable-pip-version-check -r requirements.txt
COPY boutique/ boutique/

# La version, posée par la livraison (--build-arg VERSION=v1.2.0) ; /sante la montre.
ARG VERSION=dev
ENV MBOA_VERSION=$VERSION

RUN useradd --system --uid 10001 boutique
USER boutique
EXPOSE 8000
HEALTHCHECK --interval=3s --timeout=3s --retries=20 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/sante', timeout=2)"]
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-", "boutique.app:app"]
