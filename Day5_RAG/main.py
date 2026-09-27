from openai import OpenAI
from dotenv import load_dotenv
import os
from sklearn.metrics.pairwise import cosine_similarity

load_dotenv()

client = OpenAI()

text = "Everpure, Inc. is a leading manufacturer of water filtration products, providing innovative solutions for residential, commercial, and industrial applications. With a commitment to quality and sustainability, Everpure offers a wide range of filters and systems designed to improve water quality and ensure the health and safety of consumers."



documents = [
    "Customers can rent DVDs from the store.",
    "Actors appear in many different films.",
    "Payments are recorded when customers rent movies.",
    "The weather in Bangalore is warm."
]

response = client.embeddings.create(
    model="text-embedding-3-small",
    input = documents)

document_embeddings = [
    item.embedding
    for item in response.data
]

query = "How is the weather in Bangalore?"

query_response = client.embeddings.create(
    model="text-embedding-3-small",
    input = query)

query_embedding = query_response.data[0].embedding


similarity_scores = cosine_similarity([query_embedding], document_embeddings)

print("Similarity Scores:", similarity_scores)
