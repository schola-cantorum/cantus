"""A subscriber whose own channel has the proxy lookup switched off: is the line gone, does it still work?"""

import os
import sys
import time

os.environ["https_proxy"] = sys.argv[1]
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization as s
from google.oauth2.service_account import Credentials
from google.cloud.pubsub_v1 import SubscriberClient
from google.pubsub_v1.services.subscriber.transports.grpc import (
    SubscriberGrpcTransport as T,
)

k = (
    rsa.generate_private_key(65537, 2048)
    .private_bytes(s.Encoding.PEM, s.PrivateFormat.PKCS8, s.NoEncryption())
    .decode()
)
c = Credentials.from_service_account_info(
    {"private_key": k, "client_email": "a@b", "token_uri": "https://127.0.0.1:9/t"},
    scopes=["https://www.googleapis.com/auth/pubsub"],
)
if sys.argv[2] == "1":
    c = c.with_always_use_jwt_access(True)
    ch = T.create_channel(
        "pubsub.googleapis.com:443",
        credentials=c,
        options=[
            ("grpc.max_send_message_length", -1),
            ("grpc.max_receive_message_length", -1),
            ("grpc.max_metadata_size", 4 * 1024 * 1024),
            ("grpc.keepalive_time_ms", 30000),
            ("grpc.enable_http_proxy", 0),
        ],
    )
    cl = SubscriberClient(transport=T(channel=ch))
else:
    cl = SubscriberClient(credentials=c)
f = cl.subscribe("projects/p/subscriptions/s", callback=print)
time.sleep(3)
f.cancel()
cl.close()
import importlib.metadata as m  # noqa: E402

print(
    "pubsub",
    m.version("google-cloud-pubsub"),
    "grpc",
    m.version("grpcio"),
    "option",
    sys.argv[2],
    "environment untouched",
    os.environ.get("grpc_proxy") is None,
    flush=True,
)
os._exit(0)
