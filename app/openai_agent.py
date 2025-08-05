import fitz

from langchain_openai import ChatOpenAI
from langchain_core.tools import Tool
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain.agents import AgentExecutor, OpenAIFunctionsAgent
from collections import defaultdict

from app import state
from settings import settings

# Памʼять для кількох сесій
memory_store = defaultdict(ChatMessageHistory)

# LLM
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.8,
    api_key=settings.openai_api_key
)

# Тул для підрахунку сторінок PDF
def create_pdf_page_count_tool(pdf_path_getter):
    def get_pdf_page_count(query: str) -> str:
        current_path = pdf_path_getter()
        print(f"DEBUG: indexed_pdf_path = {current_path}")
        if not current_path:
            return "Будь ласка, надайте мені файл PDF, для якого ви хочете дізнатися кількість сторінок."
        try:
            doc = fitz.open(current_path)
            page_count = doc.page_count
            doc.close()
            return f"The PDF has {page_count} pages."
        except Exception as e:
            return f"Failed to open PDF: {e}"

    return Tool.from_function(
        name="get_pdf_page_count",
        description="Count the number of pages in the currently indexed PDF file.",
        func=get_pdf_page_count
    )

# Функція для пошуку у векторному сховищі
def vectorstore_search(query: str, retriever) -> str:
    """
    Шукає у векторному сторажі та повертає зміст першого знайденого документа.
    """
    try:
        docs = retriever.get_relevant_documents(query)
        if docs:
            return "\n".join([doc.page_content for doc in docs])
        else:
            return "No relevant information found in the documents."
    except Exception as e:
        return f"Search error: {e}"

# Головна функція для створення агента
def create_agent_executor(vectorstore):
    retriever = vectorstore.as_retriever()

    get_pdf_page_count_tool = create_pdf_page_count_tool(lambda: state.indexed_pdf_path)

    rag_tool = Tool.from_function(
        name="vectorstore_retriever",
        description="Search for answers in the indexed PDF documents using a user question.",
        func=lambda question: vectorstore_search(question, retriever)
    )

    tools = [get_pdf_page_count_tool, rag_tool]

    agent = OpenAIFunctionsAgent.from_llm_and_tools(
        llm=llm,
        tools=tools
    )

    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True
    )

    agent_with_history = RunnableWithMessageHistory(
        agent_executor,
        lambda session_id: memory_store[session_id],
        input_messages_key="input",
        history_messages_key="chat_history",
        verbose=True
    )

    return agent_with_history