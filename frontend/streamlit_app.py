import os
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")
st.set_page_config(page_title="Warehouse Analytics", page_icon="📦", layout="wide")
st.title("Warehouse Analytics")
st.caption("Ask about inventory, replenishment, SKU capacity, and weekly demand.")

with st.sidebar:
    st.subheader("Sign in")
    username = st.text_input("Username", value="analyst")
    password = st.text_input("Password", value="analyst123", type="password")
    if st.button("Login"):
        try:
            response = requests.post(f"{API_URL}/api/v1/auth/login", json={"username": username, "password": password}, timeout=15)
            response.raise_for_status()
            st.session_state.token = response.json().get("access_token")
            st.success("Signed in")
        except Exception as exc:
            st.error(f"Login failed: {exc}")
    st.caption("Demo: admin/admin123, analyst/analyst123, delhi_manager/delhi123, mumbai_manager/mumbai123")

if "history" not in st.session_state:
    st.session_state.history = []
for item in st.session_state.history:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])

question = st.chat_input("Ask a warehouse analytics question")
if question:
    st.session_state.history.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        token = st.session_state.get("token")
        if not token:
            st.error("Sign in first using the sidebar.")
        else:
            try:
                response = requests.post(
                    f"{API_URL}/api/v1/chat", json={"message": question},
                    headers={"Authorization": f"Bearer {token}"}, timeout=120,
                )
                response.raise_for_status()
                result = response.json()
                st.markdown(result.get("answer", "No answer returned."))
                meta = result.get("query_metadata", {})
                if meta.get("generated_sql"):
                    with st.expander("Query details"):
                        st.code(meta["generated_sql"], language="sql")
                st.session_state.history.append({"role": "assistant", "content": result.get("answer", "")})
            except Exception as exc:
                st.error(f"Request failed: {exc}")
