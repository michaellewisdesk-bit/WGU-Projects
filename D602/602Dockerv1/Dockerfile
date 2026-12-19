FROM python:3.10.6


WORKDIR /code


COPY ./requirements.txt /code/requirements.txt


RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt


RUN pip install "fastapi[standard]"


COPY ./app /code/app


COPY airport_encodings.json /code/airport_encodings.json


COPY finalized_model.pk1 /code/finalized_model.pk1


COPY poly_tf_v2.pk1 /code/poly_tf_v2.pk1


CMD ["fastapi", "run", "app/main.py", "--port", "80"]