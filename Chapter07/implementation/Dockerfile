# The app uses only the standard library, so there is nothing to pip install
FROM python:3.11-slim
WORKDIR /app
COPY app.py database.py functions.py platform_sim.py index.html ./

# Do not run as root; orders are stored in /data, which is a volume
RUN useradd --create-home appuser && mkdir /data && chown appuser /data
USER appuser

ENV HOST=0.0.0.0 PORT=8000 DATA_DIR=/data PYTHONUNBUFFERED=1
EXPOSE 8000
HEALTHCHECK --interval=5s --timeout=3s CMD ["python", "-c", \
  "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"]
CMD ["python", "app.py"]
