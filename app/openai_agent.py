import fitz
import os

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

# # Тул для підрахунку сторінок PDF
# def create_pdf_page_count_tool(pdf_path_getter):
#     def get_pdf_page_count(query: str) -> str:
#         current_path = pdf_path_getter()
#         print(f"DEBUG: indexed_pdf_path = {current_path}")
#         if not current_path:
#             return "Будь ласка, надайте мені файл PDF, для якого ви хочете дізнатися кількість сторінок."
#         try:
#             doc = fitz.open(current_path)
#             page_count = doc.page_count
#             doc.close()
#             return f"The PDF has {page_count} pages."
#         except Exception as e:
#             return f"Failed to open PDF: {e}"

#     return Tool.from_function(
#         name="get_pdf_page_count",
#         description="Count the number of pages in the currently indexed PDF file.",
#         func=get_pdf_page_count
#     )



# Tool для створення файлу
def create_file_tool_func(filename: str) -> str:
    folder_path = "/app/data"
    file_path = os.path.join(folder_path, filename)
    if not os.path.isdir(folder_path):
        return f"Folder '{folder_path}' does not exist."
    if os.path.exists(file_path):
        return f"File '{filename}' already exists in '{folder_path}'."
    try:
        with open(file_path, "w") as f:
            f.write("")
        return f"File '{filename}' created in '{folder_path}'."
    except Exception as e:
        return f"Error creating file: {e}"

create_file_tool = Tool.from_function(
    name="create_file",
    description="Create a new empty file in the /app/data folder. Argument: filename (str).",
    func=create_file_tool_func
)

# Tool для видалення файлу
def delete_file_tool_func(filename: str) -> str:
    folder_path = "/app/data"
    file_path = os.path.join(folder_path, filename)
    if not os.path.isdir(folder_path):
        return f"Folder '{folder_path}' does not exist."
    if not os.path.isfile(file_path):
        return f"File '{filename}' does not exist in '{folder_path}'."
    try:
        os.remove(file_path)
        return f"File '{filename}' deleted from '{folder_path}'."
    except Exception as e:
        return f"Error deleting file: {e}"

delete_file_tool = Tool.from_function(
    name="delete_file",
    description="Delete a file from the /app/data folder. Argument: filename (str).",
    func=delete_file_tool_func
)

# Головна функція для створення агента
def create_agent_executor(vectorstore=None):
    tools = [create_file_tool, delete_file_tool]
    # ...додайте інші тулзи, якщо потрібно...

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
