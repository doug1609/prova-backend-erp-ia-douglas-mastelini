import os

from redis import Redis
from rq import Queue

from app.core.redis import redis_client


conexao_fila = Redis(
    host=os.environ["REDIS_HOST"],
    port=int(os.environ["REDIS_PORT"]),
    socket_connect_timeout=1,
    socket_timeout=1
)

fila_estoque = Queue(
    "estoque",
    connection=conexao_fila,
    serializer="json"
)