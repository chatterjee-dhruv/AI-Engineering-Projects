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


question = "What happens if there is a cash shortage?"
#question = "What should I do if I find a lost wallet in the store?"
#question = "What should I do a customer yells at me?"
#question = "How many vacation days do employees receive?"


results = collection.query(
    query_texts=[question],
    n_results=3
)


retrieved_chunks = results["documents"][0]
retrieved_metadatas = results["metadatas"][0]

context = []


for i, (chunk, metadata) in enumerate(zip(retrieved_chunks, retrieved_metadatas), start=1):
    context.append(f"""
        retrieval_serial_number: {i}, page: {metadata['page']}, chunk: {metadata['chunk']}, content: {chunk}
    """)

#print(context[1])
#print(context)

instr = f"""
You are a helpful assistant that answers questions based on the provided context.

Rules:

1. If the answer cannot be found in the context, say: "I don't know based on the provided policy documents."
2. Include references to the source of the information in your answer, including the page and chunk number.
3. Do not invent information or make assumptions. Only use the information provided in the context.
4. Do not provide citations if you don't know the answer based on the context.
"""

prompt = f"""
Answer the user's question using only the context provided below.

Context:
{context}

Question:
{question}
"""

#print(prompt)

openai_client = OpenAI()

response = openai_client.responses.create(
    model="gpt-5.4-mini", instructions= instr ,input=prompt, max_output_tokens=500)

print(response.output_text)