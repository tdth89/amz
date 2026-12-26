FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 HF_HOME=/cache
COPY forecasting/requirements.txt /tmp/requirements.txt
RUN python -m pip install --no-cache-dir -r /tmp/requirements.txt
COPY src/forecasting/ src/forecasting/
COPY forecasting/ forecasting/
RUN python -m pytest -q forecasting/tests
CMD ["python", "-m", "forecasting.backtest"]
