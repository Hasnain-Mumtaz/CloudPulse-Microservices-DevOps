FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir flask requests flask-cors
COPY app.py .
EXPOSE 5002
CMD ["python", "app.py"]