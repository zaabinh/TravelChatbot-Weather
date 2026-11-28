# Python 3.13 + scikit-learn 1.8.0 must match the versions the model pickles were built with.
FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 MODEL_DIR=models/v1
WORKDIR /srv
COPY api_build/requirements.txt api_build/requirements.txt
RUN pip install -r api_build/requirements.txt
COPY weather_ml weather_ml
COPY api_build/app api_build/app
COPY data data
COPY models models
RUN useradd --system --uid 10001 app
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
  CMD python -c "import os,urllib.request as u; u.urlopen('http://127.0.0.1:%s/health' % os.environ.get('PORT','8000'), timeout=3)"
CMD ["sh", "-c", "exec uvicorn api_build.app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]
