"""Customer GUI. Run: python -m streamlit run app.py --server.address 127.0.0.1"""

import uuid

import requests
import streamlit as st

N8N = "http://127.0.0.1:5678"
CUSTOMERS = {"A": "Fatima (A)", "B": "Ahmed (B)"}


def webhook_url(test_mode: bool) -> str:
    return f"{N8N}/webhook-test/customer" if test_mode else f"{N8N}/webhook/customer"


def post(payload: dict, test_mode: bool) -> tuple[int | None, dict]:
    try:
        r = requests.post(webhook_url(test_mode), json=payload, timeout=180)
    except requests.RequestException as exc:
        return None, {"reply": f"Could not reach n8n: {exc.__class__.__name__}. Is it running?"}
    try:
        body = r.json()
    except ValueError:
        body = {"reply": r.text[:500] or "(empty response)"}
    return r.status_code, body


st.set_page_config(page_title="Customer support", page_icon="📦")
st.title("Customer support")
st.caption("Demo only: the selector simulates identity. A real system would use a verified login.")

customer = st.radio("Customer", list(CUSTOMERS), format_func=CUSTOMERS.get, horizontal=True)

if st.session_state.get("customer") != customer or "last_payload" not in st.session_state:
    st.session_state.customer = customer
    st.session_state.last_payload = None
    st.session_state.last_result = None

st.checkbox("Test URL (/webhook-test/customer, while n8n listens for a test event)", key="test_mode")
st.text_area("Message", max_chars=500, placeholder="Where is order A101?", key="message")

def on_send() -> None:
    text = st.session_state.message.strip()
    if not text:
        st.session_state.last_result = (None, {"reply": "Type a message first."}, "Send")
        return
    payload = {"customer": st.session_state.customer, "event": f"evt-{uuid.uuid4().hex[:12]}",
               "message": text}
    st.session_state.last_payload = payload
    st.session_state.last_result = (*post(payload, st.session_state.test_mode), "Send")


def on_replay() -> None:
    payload = st.session_state.last_payload
    if payload:
        st.session_state.last_result = (*post(payload, st.session_state.test_mode), "Replay")


col1, col2 = st.columns(2)
col1.button("Send", type="primary", on_click=on_send)
col2.button("Replay same event", on_click=on_replay, disabled=not st.session_state.last_payload)

result = st.session_state.last_result
if result:
    status, body, how = result
    st.subheader("Response")
    if status == 200:
        st.success(body.get("reply", "(no reply field)"))
    else:
        st.error(body.get("reply", body))
    if body.get("reference"):
        st.write(f"Reference: **{body['reference']}**")
    with st.expander("Request details"):
        st.json({"via": how, "http_status": status, "payload": st.session_state.last_payload,
                 "response": body})
