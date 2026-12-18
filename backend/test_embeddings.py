from services.embedding_service import generate_embedding

text = "Death benefit insurance claim"

vector = generate_embedding(text)

print("Dimensions:", len(vector))
print("First 10 values:", vector[:10])