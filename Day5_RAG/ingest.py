from pathlib import Path
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
import chromadb
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
from dotenv import load_dotenv

load_dotenv()


PDF_PATH = Path("data/Sample_Store_Operational_Policies.pdf")

reader = PdfReader(PDF_PATH)

pages = []

for page_number, page in enumerate(reader.pages, start=1):
    text = page.extract_text() or ""

    if text.strip():
        pages.append({
            "page": page_number,
            "text": text
        })

print(f"Extracted {len(pages)} pages")
#print(pages[0]["text"][:1000])

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
    separators=["\n\n", "\n", ". ", " ", ""]
)
chunks = []


for page in pages:

    page_chunks = text_splitter.split_text(page["text"])

    for chunk_number, chunk_text in enumerate(page_chunks):

        chunks.append({
            "id": f"{PDF_PATH.stem}-p{page['page']}-c{chunk_number}",
            "text": chunk_text,
            "metadata": {
                "source": PDF_PATH.name,
                "page": page["page"],
                "chunk": chunk_number
            }
        })

print(f"Created {len(chunks)} chunks")

for chunk in chunks[:3]:
    print("=" * 80)
    print(chunk["id"])
    print(chunk["metadata"])
    print(chunk["text"])



embedding_function = OpenAIEmbeddingFunction(
    model_name="text-embedding-3-small"
)

chroma_client = chromadb.PersistentClient(
    path="./chroma_db"
)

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

print(f"Documents stored in Chroma: {collection.count()}")