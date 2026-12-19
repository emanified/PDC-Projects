# Distributed Document Service

Chapter 6 project. Three small programs that work on the same text files, one
for each tool in the chapter. They all run on one computer but only talk to each
other over the network.

```powershell
pip install -r requirements.txt
```

Every server and worker needs its own terminal.

## 1. Sockets (`socket_files`)

A file server. Files are sent over TCP in 1024-byte chunks, and every client
gets its own thread. The status check uses UDP.

```powershell
python server.py
python client.py status
python client.py list
python client.py get distributed.txt
```

## 2. Celery (`celery_wordcount`)

Counts the words of a document. Each line becomes a task, RabbitMQ keeps the
tasks in a queue and the two workers share them.

```powershell
docker run --rm -d --name pdc-rabbitmq -p 127.0.0.1:5672:5672 rabbitmq:4-alpine
celery -A tasks worker --pool=solo --loglevel=info -n worker1@%h
celery -A tasks worker --pool=solo --loglevel=info -n worker2@%h
python count_document.py
docker stop pdc-rabbitmq
```

RabbitMQ takes about 20 seconds to start. `--pool=solo` is needed on Windows.

## 3. Pyro4 (`pyro_pipeline`)

Three remote objects in a chain: the first splits the text into words, the
second counts them and the third picks the top five. They find each other by
name through the name server.

```powershell
pyro4-ns
python stage_server.py 3
python stage_server.py 2
python stage_server.py 1
python client.py
```

The servers have no login, so they only listen on 127.0.0.1.
