import streamlit as st
import requests

# Адреса FastAPI бекенду
API_URL = "http://app:8000" # http://app:8000 # Якщо ви запускаєте Streamlit в Docker, використовуйте ім'я сервісу

st.title("GenAI PDF Agent")

# Створюємо дві вкладки: для завантаження PDF та для запитань до агента
tab1, tab2 = st.tabs(["Upload PDF", "Ask Agent"])

with tab1:
    st.header("Upload PDF for indexing")
    uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"])

    if uploaded_file is not None:
        # Зберігаємо файл локально, щоб бекенд міг його індексувати
        with open("data/uploaded.pdf", "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.success("File uploaded successfully! Now go to 'Ask Agent' tab.")

        # Відправляємо запит на індексацію файлу на бекенд
        index_response = requests.post(f"{API_URL}/index_pdf", json={"path": "data/uploaded.pdf"})
        if index_response.status_code == 200:
            st.info("PDF indexed, the agent is ready to answer questions!")
        else:
            st.error(f"Indexing error: {index_response.text}")

with tab2:
    st.header("Ask your question")
    question = st.text_input("Enter your question:")

    if st.button("Get Answer") and question:
        # Надсилаємо питання до FastAPI і отримуємо відповідь
        response = requests.post(f"{API_URL}/query", json={"question": question})
        if response.status_code == 200:
            answer = response.json().get("answer")
            st.markdown("### Agent's answer:")
            st.write(answer)
        else:
            st.error(f"Error: {response.text}")
