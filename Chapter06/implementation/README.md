# Distributed Document Service

A distributed Python project for Chapter 6. Three small programs work with the
same documents, each using one of the chapter's tools. Everything runs on one
computer, but each part is a separate process that only communicates over the
network.

| Folder | Tool | What it does |
|---|---|---|
| `socket_files` | sockets | file server and client with their own protocol |
| `celery_wordcount` | Celery, RabbitMQ | word count shared between workers |
| `pyro_pipeline` | Pyro4 | three remote objects called in a chain |

## Chapter 6 concepts used

| Concept | Where it appears |
|---|---|
| Client-server, TCP | `LIST` and `GET` requests on port 9999 |
| One data socket per client | `handle_client()` in its own thread |
| File transfer in chunks | 1024 bytes at a time |
| UDP | status check on port 9998, with a timeout |
| Message broker, task queue | RabbitMQ holds tasks until a worker is free |
| `@app.task`, `delay()` | `tasks.py` and `count_document.py` |
| Remote method invocation | `@Pyro4.expose` and `Pyro4.Proxy` |
| Name server | stages are found by name, not by address |
| Chain topology | stage 1 calls stage 2, stage 2 calls stage 3 |

## Run

```powershell
pip install -r requirements.txt
```

Each server or worker needs its own terminal with the virtual environment
activated. Stop them with Ctrl+C (Ctrl+Break for Pyro4 if Ctrl+C is ignored).

**1. Sockets** (in `socket_files`)

```powershell
python server.py
python client.py status
python client.py list
python client.py get distributed.txt
```

**2. Celery** (in `celery_wordcount`). RabbitMQ runs in Docker; give it about
20 seconds to start.

```powershell
docker run --rm -d --name pdc-rabbitmq -p 127.0.0.1:5672:5672 rabbitmq:4-alpine
celery -A tasks worker --pool=solo --loglevel=info -n worker1@%h
celery -A tasks worker --pool=solo --loglevel=info -n worker2@%h
python count_document.py
docker stop pdc-rabbitmq
```

`--pool=solo` is used because Celery's default pool does not support Windows.

**3. Pyro4** (in `pyro_pipeline`). The name server first, then each stage:

```powershell
pyro4-ns
python stage_server.py 3
python stage_server.py 2
python stage_server.py 1
python client.py
```

## How it is verified

- Sockets: a 3 MB file arrived identical, five downloads ran at the same time,
  and a request for a file outside `documents` was refused.
- Celery: the merged counts must equal a local count. With two workers, each
  one handled 3 of the 6 tasks.
- Pyro4: the answer must come back through stages 3, 2, 1.

The servers listen on 127.0.0.1 only. They have no login, so they should not
be opened to a real network as they are.
