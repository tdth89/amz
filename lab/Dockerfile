FROM python:3.12-slim
WORKDIR /app
COPY lab/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY lab/ lab/
COPY forecasting/history.csv forecasting/daily.csv forecasting/
RUN python -m pytest -q lab/tests
CMD ["python","-m","lab.demo"]
