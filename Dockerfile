FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
ENV TZ="Europe/Paris"
COPY ./collecte_infos.py ./gbfs.json .
CMD ["python", "collecte_infos.py"]