FROM python:3.14-slim

WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py ./

ENV PORT=8080
ENV PYTHONUNBUFFERED=1
EXPOSE 8080
USER 1000:1000

CMD ["python3", "app.py"]
