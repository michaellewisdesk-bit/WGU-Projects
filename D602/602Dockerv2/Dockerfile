FROM python:3.10.6


WORKDIR /code


COPY ./code /code


COPY ./requirements.txt /code/requirements.txt


RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt


RUN pip install "fastapi[standard]"


COPY ./app /code/app


CMD ["fastapi", "run", "app/main.py", "--port", "80"]