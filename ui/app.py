import streamlit as st
import requests

# Адреса FastAPI бекенду
API_URL = "http://app:8000" # http://app:8000 # Якщо ви запускаєте Streamlit в Docker, використовуйте ім'я сервісу

st.title("Files manager")

# Створюємо дві вкладки: для завантаження PDF та для запитань до агента
tab1, tab2 = st.tabs(["Files in the folder", "Ask Agent"])

with tab1:
    st.header("Files in folder")
    if st.button("Оновити"):
        st.session_state['refresh_files'] = True
    if 'refresh_files' not in st.session_state:
        st.session_state['refresh_files'] = False

    if st.session_state['refresh_files'] or True:
        try:
            resp = requests.post(f"{API_URL}/get_files")
            if resp.status_code == 200:
                files = resp.json().get("files", [])
                if files:
                    st.write("Files in 'data':")
                    for f in files:
                        st.write(f"- {f['name']} ({f['size']} bytes)")
                else:
                    st.write("No files found in 'data' folder.")
            else:
                st.error(f"Error fetching file list: {resp.text}")
        except Exception as e:
            st.error(f"Failed to fetch files: {e}")
        st.session_state['refresh_files'] = False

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
