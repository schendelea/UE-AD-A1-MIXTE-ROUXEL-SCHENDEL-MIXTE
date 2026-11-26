FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt /app
RUN pip install --no-cache-dir -r requirements.txt
ADD ./booking /app/
CMD ["python","-u","booking.py"]
