from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
import chromadb
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
from dotenv import load_dotenv

load_dotenv()  # This loads the variables from your .env file


PDF_PATH = "./data/Sample_Store_Operational_Policies.pdf"

full_text = PdfReader(PDF_PATH)
pages = []

for page_number, page in enumerate(full_text.pages, start=1):
    pages.append({
        "page_number": page_number,
        "text": page.extract_text()
    })

print(pages)

chunks = []

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
    length_function=len,
    separators=["\n\n", "\n", ". ", " ", ""]
)

for page in pages:

   page_chunks = text_splitter.split_text(page["text"])

   for chunk_number, chunk in enumerate(page_chunks, start=1):
        chunks.append({
            "id": f"page_{page['page_number']}_chunk_{chunk_number}",
            "text": chunk,
            "metadata": {
                "source": PDF_PATH,
                "page": page["page_number"],
                "chunk": chunk_number
            }
        })

print(f"Created {len(chunks)} chunks")

embedding_function = OpenAIEmbeddingFunction(
    model_name="text-embedding-3-small"
)

chroma_client = chromadb.PersistentClient(path="./chroma_db")

collection = chroma_client.get_or_create_collection(
    name="store_policies",
    embedding_function=embedding_function
)

ids = [chunk["id"] for chunk in chunks]

documents = [chunk["text"] for chunk in chunks]

metadatas = [chunk["metadata"] for chunk in chunks]

collection.upsert(
    ids=ids,
    documents=documents,
    metadatas=metadatas
)