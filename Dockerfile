FROM python:3.12-slim-bookworm
WORKDIR /srv
ENV PYTHONDONTWRITEBYTECODE=1
COPY seekweft seekweft
COPY web web
COPY examples examples
RUN python -m compileall -q seekweft examples
EXPOSE 8717
CMD ["python","-m","seekweft","--host","0.0.0.0"]
