FROM python:3.10-slim
WORKDIR /app

COPY requirements.txt /app/requirements.txt
# RUN pip install --no-cache-dir -r /app/requirements.txt
RUN pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu -r /app/requirements.txt

# copy source code
COPY ./src /app/src
COPY ./uploads /app/uploads

# expose port
EXPOSE 8000

# add src to python path at runtime via env
ENV PYTHONPATH=/app/src

# default command (for container used as API)
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
