import streamlit as st
import requests
import uuid
st.title('E-commerce Support Agent')
if 'messages' not in st.session_state: st.session_state.messages = []
if 'customer' not in st.session_state: st.session_state.customer = uuid.uuid4().hex
if st.sidebar.checkbox('Use shared demo customer (ORD1001)'): customer = 'demo'
else: customer = st.session_state.customer
for m in st.session_state.messages:
    with st.chat_message(m['role']): st.markdown(m['content'])
if prompt := st.chat_input('Ask about products, orders, FAQs or tickets'):
    history = '\n'.join(m['role']+': '+m['content'] for m in st.session_state.messages[-8:])
    st.session_state.messages.append({'role':'user','content':prompt})
    with st.chat_message('user'): st.markdown(prompt)
    with st.chat_message('assistant'):
        with st.spinner('Working...'):
            try:
                r = requests.post('http://127.0.0.1:8000/chat',json={'message':prompt,'session':customer,'history':history},timeout=180)
                r.raise_for_status(); answer = r.json()['answer']
            except requests.RequestException: answer = 'Backend unavailable or timed out. Check before retrying a cart or ticket action.'
        st.markdown(answer)
    st.session_state.messages.append({'role':'assistant','content':answer})
