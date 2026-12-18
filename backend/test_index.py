from elasticsearch import Elasticsearch
from getpass import getpass

password ="tS*A*89aSm90qOqe=u3a"

client = Elasticsearch(
    "https://localhost:9200",
    ca_certs="http_ca.crt",
    basic_auth=("elastic", password)
)

INDEX_NAME = "insurance_policies_demo"

mapping = {
    "properties": {
        "policy_id": {"type": "keyword"},
        "policy_type": {"type": "keyword"},
        "page_number": {"type": "integer"},
        "section": {"type": "text"},
        "content": {"type": "text"}
    }
}

if not client.indices.exists(index=INDEX_NAME):

    client.indices.create(
        index=INDEX_NAME,
        mappings=mapping
    )

    print("Index created successfully")

else:
    print("Index already exists")

policies = [
    {
        "policy_id": "POL-001",
        "policy_type": "Property Insurance",
        "page_number": 12,
        "section": "Water Damage Coverage",
        "content": "Accidental water damage caused by a burst pipe is covered up to 1500 USD."
    },
    {
        "policy_id": "POL-001",
        "policy_type": "Property Insurance",
        "page_number": 15,
        "section": "Exclusions",
        "content": "Water damage caused by flooding or gradual leakage is excluded."
    },
    {
        "policy_id": "POL-002",
        "policy_type": "Vehicle Insurance",
        "page_number": 8,
        "section": "Collision Coverage",
        "content": "Vehicle damage caused by accidental collision is covered up to 5000 USD."
    }
]

for index, policy in enumerate(policies):

    client.index(
        index=INDEX_NAME,
        id=index + 1,
        document=policy
    )

client.indices.refresh(index=INDEX_NAME)

print("Policies indexed successfully")

response = client.search(
    index=INDEX_NAME,
    query={
        "bool": {
            "must": [
                {
                    "match": {
                        "content": "water damage"
                    }
                }
            ],
            "filter": [
                {
                    "term": {
                        "policy_id": "POL-001"
                    }
                }
            ]
        }
    }
)

for hit in response["hits"]["hits"]:
    print(hit["_source"])