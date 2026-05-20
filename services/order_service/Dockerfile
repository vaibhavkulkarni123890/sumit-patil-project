FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN python manage.py collectstatic --noinput || true
EXPOSE 8002
CMD ["sh", "-c", "python manage.py migrate && gunicorn --bind 0.0.0.0:8002 --workers 2 --timeout 120 order_service.wsgi:application"]
