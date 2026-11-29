import streamlit as st
import chromadb
import anthropic
import os
from dotenv import load_dotenv

# Add at very top of app.py after imports
from setup_cloud import build_db_if_needed
build_db_if_needed() # Builds DB on first startup

load_dotenv()

st.set_page_config(page_title='Ask EPS', page_icon='■', layout='centered')

# EPS Brand colors: Blue #003087, White, Gold #FFB81C
st.markdown('''
<style>
    .stApp { background-color: #f0f4ff; }
    .stChatMessage { border-radius: 12px; }
    .stChatMessage [data-testid="stMarkdownContainer"],
    .stChatMessage [data-testid="stMarkdownContainer"] p,
    .stChatMessage [data-testid="stMarkdownContainer"] li,
    .stChatMessage [data-testid="stMarkdownContainer"] strong {
        color: #111111 !important;
    }
    .stChatMessage a {
        color: #003087 !important;
    }
    h1 { color: #003087 !important; }
</style>
''', unsafe_allow_html=True)

# Sidebar with info
with st.sidebar:
    st.image('https://resources.finalsite.net/images/f_auto,q_auto/v1751030829/everettsdorg/r3efiin8jiqo9ipyxrwz/EPS-logo-color500px-white1.png',
             width=150)
    st.markdown('### About This App')
    st.markdown('Built by **Krish Thammineni**')
    st.markdown('Rising 11th Grade — Everett Public Schools')
    st.markdown('Summer 2026 Project')
    st.divider()
    st.markdown('**How it works:**')
    st.markdown('1. Your question is searched against EPS website content')
    st.markdown('2. Most relevant sections are found using AI')
    st.markdown('3. Claude answers using only official EPS content')
    st.divider()
    if st.button('Clear Conversation'):
        st.session_state.messages = []
        st.rerun()
    st.divider()
    st.markdown('**Found a wrong answer?**')
    feedback_url = 'https://forms.gle/yQKb5ZKAEhxmTE458'
    st.markdown(f'[Report an issue]({feedback_url})')
    st.markdown('Your feedback makes this better!')

# Load agent — cached so it only loads once
def get_anthropic_api_key():
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        try:
            api_key = st.secrets['ANTHROPIC_API_KEY']
        except Exception as exc:
            raise RuntimeError(
                'Set ANTHROPIC_API_KEY in the environment or Streamlit secrets.'
            ) from exc
    return api_key


@st.cache_resource
def load_agent():
    client = chromadb.PersistentClient(path='data/vectordb')
    collection = client.get_collection('eps_knowledge')
    ai = anthropic.Anthropic(api_key=get_anthropic_api_key())
    return collection, ai

collection, ai_client = load_agent()
def ask_eps(question):
    global collection, ai_client
    question_lower = question.lower()
    is_ap_question = ' ap ' in f' {question_lower} ' or 'advanced placement' in question_lower
    is_calendar_question = any(keyword in question_lower for keyword in (
        'first day', 'start of school', 'start school',
        'school year start', 'when does school start'
    ))
    result_count = 8 if is_ap_question else 4
    try:
        results = collection.query(query_texts=[question], n_results=result_count)
    except chromadb.errors.NotFoundError:
        load_agent.clear()
        collection, ai_client = load_agent()
        results = collection.query(query_texts=[question], n_results=result_count)

    if is_ap_question:
        existing_ids = set(results['ids'][0])
        for page_name in (
            'academics',
            'high_school_course_catalog_2026_2027',
            'middle_school_course_catalog_2026_2027',
        ):
            ap_results = collection.get(
                where={'page_name': page_name},
                where_document={'$contains': 'AP'},
            )
            for i, doc in enumerate(ap_results['documents']):
                if ap_results['ids'][i] not in existing_ids:
                    results['documents'][0].append(doc)
                    results['metadatas'][0].append(ap_results['metadatas'][i])
                    results['ids'][0].append(ap_results['ids'][i])
                    existing_ids.add(ap_results['ids'][i])

    if is_calendar_question:
        existing_ids = set(results['ids'][0])
        calendar_results = collection.get(where={'page_name': 'calendar'})
        for i, doc in enumerate(calendar_results['documents'][:2]):
            if calendar_results['ids'][i] not in existing_ids:
                results['documents'][0].append(doc)
                results['metadatas'][0].append(calendar_results['metadatas'][i])
                results['ids'][0].append(calendar_results['ids'][i])
                existing_ids.add(calendar_results['ids'][i])

    context = ''
    sources = []
    seen_sources = set()
    for i, doc in enumerate(results['documents'][0]):
        meta = results['metadatas'][0][i]
        context += f'[Source: {meta["source_url"]}]\n{doc}\n\n'
        source_url = meta.get('source_url', '')
        source_type = meta.get('source_type', 'web')
        source_key = (source_url, source_type)
        if source_url and source_key not in seen_sources:
            seen_sources.add(source_key)
            sources.append(source_key)
    msg = ai_client.messages.create(
        model='claude-sonnet-4-6', max_tokens=600,
        messages=[{'role':'user','content':f'''You are a helpful assistant
for Everett Public Schools. Answer ONLY from the context below.
Do not include source URLs in your answer - they will be shown separately.
For questions about AP or Advanced Placement classes, list only course names
that are explicitly present in the context. Do not infer or invent additional
AP courses, and distinguish offered courses from general AP pathway examples.
CONTEXT: {context}
QUESTION: {question}'''}]
    )
    return msg.content[0].text, sources

# Page header
st.title('■ Ask EPS Agent')
st.caption('Ask anything about Everett Public Schools — answers from the official website')
st.divider()

# Initialize chat history
if 'messages' not in st.session_state:
    st.session_state.messages = []
    st.session_state.messages.append({
        'role':'assistant',
        'content':'Hi! I am the EPS AI assistant. Ask me anything about Everett Public Schools!'
    })

# Show suggested questions only at start
if len(st.session_state.messages) <= 1:
    st.markdown('**Try asking:**')
    cols = st.columns(2)
    suggestions = [
    "When does school start?",
    "How do I apply for free lunch?",
    "What are the school hours?",
    "When is spring break?",
]
    for i, s in enumerate(suggestions):
        if cols[i%2].button(s):
            st.session_state.messages.append({'role':'user','content':s})
            with st.chat_message('user'): st.write(s)
            with st.chat_message('assistant'):
                with st.spinner('Searching...'):
                    answer, sources = ask_eps(s)
                st.write(answer)
                if sources:
                    st.markdown('**■ Sources:**')
                    for url, stype in sources:
                        icon = '[PDF]' if stype == 'pdf' else '[WEB]'
                        label = 'PDF Document' if stype == 'pdf' else 'EPS Website'
                        page = url.split('/')[-1].replace('-', ' ').title()
                        st.markdown(f'{icon} **{label}** - [{page}]({url})')
            st.session_state.messages.append({'role':'assistant','content':answer, 'sources':sources})
            st.rerun()

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg['role']):
        st.write(msg['content'])
        if msg['role'] == 'assistant' and msg.get('sources'):
            st.markdown('**■ Sources:**')
            for url, stype in msg['sources']:
                icon = '[PDF]' if stype == 'pdf' else '[WEB]'
                label = 'PDF Document' if stype == 'pdf' else 'EPS Website'
                page = url.split('/')[-1].replace('-', ' ').title()
                st.markdown(f'{icon} **{label}** - [{page}]({url})')

# Chat input
if prompt := st.chat_input('Ask about EPS...'):
    # Show user message
    st.session_state.messages.append({'role':'user','content':prompt})
    with st.chat_message('user'):
        st.write(prompt)
    # Get and show agent answer
    with st.chat_message('assistant'):
        with st.spinner('Searching EPS website...'):
            answer, sources = ask_eps(prompt)
        st.write(answer)
        if sources:
            st.markdown('**■ Sources:**')
            for url, stype in sources:
                icon = '[PDF]' if stype == 'pdf' else '[WEB]'
                label = 'PDF Document' if stype == 'pdf' else 'EPS Website'
                page = url.split('/')[-1].replace('-', ' ').title()
                st.markdown(f'{icon} **{label}** - [{page}]({url})')
    st.session_state.messages.append({'role':'assistant','content':answer, 'sources':sources})