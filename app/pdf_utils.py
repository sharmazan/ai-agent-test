from settings import settings

from langchain_community.document_loaders import PyPDFLoader
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma

# Ініціалізуємо генератор embeddingів з OpenAI
embeddings = OpenAIEmbeddings()

def load_and_index_pdf(pdf_path: str):
    """
    Завантажує PDF, розбиває на документи, створює embedding-и та індексує в Chroma.
    Якщо база існує — перезаписує.
    """
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()

    persist_directory = settings.chroma_persist_dir or "chroma_db"

    # # Якщо існує стара база — видаляємо її
    # if os.path.exists(persist_directory):
    #     shutil.rmtree(persist_directory)
    # os.makedirs(persist_directory, exist_ok=True)

    vectorstore = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        collection_name=settings.chroma_collection_name,
        persist_directory=persist_directory
    )
    print(f"Indexed {len(documents)} documents from {pdf_path} into Chroma at {persist_directory}")

    return vectorstore
