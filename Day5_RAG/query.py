import chromadb
from dotenv import load_dotenv
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
from openai import OpenAI

load_dotenv()


embedding_function = OpenAIEmbeddingFunction(
    model_name="text-embedding-3-small"
)


chroma_client = chromadb.PersistentClient(
    path="./chroma_db"
)


collection = chroma_client.get_collection(
    name="store_policies",
    embedding_function=embedding_function
)


question = "How many vacation days do employees receive?"


results = collection.query(
    query_texts=[question],
    n_results=3
)


#print(results)

# for i in range(len(results["documents"][0])):

#     print("=" * 80)

#     print("ID:")
#     print(results["ids"][0][i])

#     print("\nMETADATA:")
#     print(results["metadatas"][0][i])

#     print("\nDOCUMENT:")
#     print(results["documents"][0][i])

#     print("\nDISTANCE:")
#     print(results["distances"][0][i])


retrieved_chunks = results["documents"][0]

context = "\n\n".join(retrieved_chunks)

#print(context)

prompt = f"""
Answer the user's question using only the context provided below.

If the answer cannot be found in the context, say:
"I don't know based on the provided policy documents."

Context:
{context}

Question:
{question}
"""

#print(prompt)

openai_client = OpenAI()

response = openai_client.responses.create(
    model="gpt-5.4-mini", input=prompt, max_output_tokens=500)

print(response.output_text)