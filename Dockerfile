FROM python:3.9-bullseye
ARG CI_JOB_TOKEN

RUN mkdir -p /srv/elsa
WORKDIR /srv/elsa
COPY . .
RUN ls -la
RUN apt-get update
RUN apt-get install -y --no-install-recommends --no-install-suggests gcc autoconf libc6-dev curl libssl-dev libffi-dev
RUN wget https://s3.amazonaws.com/rds-downloads/rds-combined-ca-bundle.pem
RUN pip install --upgrade pip
RUN pip install poetry==1.6.0
RUN poetry --version
RUN poetry install
RUN poetry export -f requirements.txt --output requirements.txt --without-hashes
RUN pip install -r requirements.txt
RUN pip install git+https://gitlab-ci-token:${CI_JOB_TOKEN}@gitlab.com/elsacorp/backend/braze/braze-message.git@v2#egg=braze --upgrade --force-reinstall

CMD ["uvicorn", "main:app", "--host=0.0.0", "--log-level=debug", "--workers=4", "--timeout-keep-alive=20"]