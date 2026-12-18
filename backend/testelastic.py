from elasticsearch import Elasticsearch
from getpass import getpass

password ="tS*A*89aSm90qOqe=u3a"

client = Elasticsearch(
    "https://localhost:9200",
    ca_certs="http_ca.crt",
    basic_auth=("elastic", password)
)

print(client.info())