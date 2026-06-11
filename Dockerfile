# Dockerfile
FROM python:3.12-slim

WORKDIR /app

# Копируем зависимости отдельно — Docker кэширует этот слой
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем весь проект
COPY . .

# Порт приложения
EXPOSE 8000

# Запуск через uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]