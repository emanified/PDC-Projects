"""
Chapter 6 Project, part 2: the Celery app and its task

Start a worker (in this folder), and more workers with other names:
    celery -A tasks worker --pool=solo --loglevel=info -n worker1@%h
--pool=solo is needed because Celery's default pool does not work on Windows.
"""
import re
import time
from collections import Counter

from celery import Celery

app = Celery("tasks",
             broker="amqp://guest:guest@127.0.0.1:5672//",   # RabbitMQ
             backend="rpc://")                               # results come back


@app.task(bind=True)
def count_words(self, lines):
    """Count the words in one piece of the document."""
    time.sleep(0.5)                       # pretend the piece is large
    words = re.findall(r"[a-z]+", " ".join(lines).lower())
    return self.request.hostname, dict(Counter(words))
