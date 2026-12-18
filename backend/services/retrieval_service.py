from services.embedding_service import generate_embedding

INDEX_NAME = "insurance_policy_pages_v2"


def keyword_search(client, query_text, document_id):

    response = client.search(
        index=INDEX_NAME,
        size=10,
        query={
            "bool": {
                "must": {
                    "match": {
                        "content": query_text
                    }
                },
                "filter": {
                    "term": {
                        "document_id": document_id
                    }
                }
            }
        }
    )

    return response["hits"]["hits"]

def semantic_search(client, query_text, document_id):

    query_vector = generate_embedding(
        query_text,
        is_query=True
    )

    response = client.search(
        index=INDEX_NAME,
        size=10,
        query={
            "knn": {
                "field": "embedding",
                "query_vector": query_vector,
                "k": 10,
                "num_candidates": 50,
                "filter": {
                    "term": {
                        "document_id": document_id
                    }
                }
            }
        }
    )

    return response["hits"]["hits"]

def reciprocal_rank_fusion(keyword_results, vector_results):

    ranked_documents = {}

    k = 60

    for results in [keyword_results, vector_results]:

        for rank, hit in enumerate(results, start=1):

            doc_id = hit["_id"]

            if doc_id not in ranked_documents:

                ranked_documents[doc_id] = {
                    "document": hit["_source"],
                    "rrf_score": 0
                }

            ranked_documents[doc_id]["rrf_score"] += (
                1 / (k + rank)
            )

    sorted_documents = sorted(
        ranked_documents.values(),
        key=lambda item: item["rrf_score"],
        reverse=True
    )

    return sorted_documents

def hybrid_search(client, query_text, document_id, top_k=3):

    keyword_results = keyword_search(
        client,
        query_text,
        document_id
    )

    vector_results = semantic_search(
        client,
        query_text,
        document_id
    )

    final_results = reciprocal_rank_fusion(
        keyword_results,
        vector_results
    )

    return final_results[:top_k]

