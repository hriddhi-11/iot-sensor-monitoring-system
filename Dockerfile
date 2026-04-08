FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
ENV FLASK_APP=iot_system.py
ENV PYTHONUNBUFFERED=1
CMD [ "python", "iot_system.py" ]