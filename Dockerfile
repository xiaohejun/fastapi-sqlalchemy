FROM python:3.13-bookworm

ENV PYTHONUNBUFFERED=1
ENV HOST=0.0.0.0
ENV PORT=8000

WORKDIR /code
COPY . /code/

RUN pip config set global.index-url http://mirrors.aliyun.com/pypi/simple/ 
RUN pip config set install.trusted-host mirrors.aliyun.com

RUN pip install --upgrade pip \
    && pip install -r requirements.txt

# CMD uvicorn app.application:app --host ${HOST} --port ${PORT}
