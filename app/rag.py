import chromadb

client = chromadb.Client()
collection = client.get_or_create_collection("policies")

def load_policies():
    with open("data/policies.txt", encoding="utf-8-sig") as file:
        text = file.read()

    chunks = [part.strip() for part in text.split("\n\n") if part.strip()]
    ids = [f"chunk-{number}" for number in range(len(chunks))]
    collection.upsert(documents=chunks, ids=ids)
    return len(chunks)

def search_policies(question):
    result = collection.query(query_texts=[question], n_results=2)
    return "\n".join(result["documents"][0])

if __name__ == "__main__":
    print("Chunks stored:", load_policies())
    print(search_policies("Can I send my shoes back?"))