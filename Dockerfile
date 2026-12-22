FROM python:3.14-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends stockfish \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir /data && chown 10001:10001 /data
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY bot.py banter.py memory.py .
USER 10001:10001
ENV DATA_DIR=/data
CMD ["python", "-u", "bot.py"]
