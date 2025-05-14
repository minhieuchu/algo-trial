FROM python:3.11
WORKDIR /code
COPY ./requirements.txt /code/requirements.txt
RUN pip install --no-cache-dir -r /code/requirements.txt
COPY . /code/app
RUN rm -rf app/tests
RUN chmod +x app/entrypoint.sh
ENTRYPOINT ["/code/app/entrypoint.sh"]
