import streamlit as st

import os

from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_community.document_loaders import FileSystemBlobLoader
from langchain_community.document_loaders.generic import GenericLoader
from langchain_community.document_loaders.parsers import PyPDFParser

from langchain_community.embeddings import GPT4AllEmbeddings
from langchain_community.vectorstores import FAISS

from langchain_community.llms.llamacpp import LlamaCpp

# from langchain.llms import HuggingFaceHub
from langchain.memory import ConversationBufferMemory
from langchain.chains.conversational_retrieval.base import ConversationalRetrievalChain
from langchain.prompts import (
    ChatPromptTemplate,
    HumanMessagePromptTemplate,
    SystemMessagePromptTemplate,
)

from html_templates import css, bot_template, user_template
# from langchain.llms import HuggingFaceHub

from dotenv import load_dotenv


# Page Layout main components 

head_container = st.container(border=True)
chat_container = st.container(border=True,height=400)
prompt_container = st.container(border=True)


def get_text_chunks(all_articles) -> list:
    """
    Splits a long text into smaller chunks.

    Args:
        all_articles (str): The full text to be split into chunks.

    Returns:
        list: A list of text chunks.
    """
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = text_splitter.split_documents(all_articles)
    return chunks


def get_vectorstore() -> FAISS:
    """
    Retrieves or creates a vector store for text chunks.

    Returns:
        FAISS: A FAISS vector store.
    """
    embeddings = GPT4AllEmbeddings()
    if not os.path.exists("./db"):
        print("CREATING DB",flush=True)

        loader = GenericLoader(
            blob_loader=FileSystemBlobLoader(
                    path="./data/LANGCHAIN/",
                    glob="*.pdf",
                ),
            blob_parser=PyPDFParser(),
        )
        docs = loader.load()
        text_chunks = get_text_chunks(docs)
        
        vectorstore = FAISS.from_documents(text_chunks, embeddings)
        vectorstore.save_local("./db")
    else:
        print("Loading vectorstore from disk",flush=True)
        # vectorstore = FAISS(
        #     persist_directory="./db", embedding_function=embeddings
        # )
        vectorstore = FAISS.load_local("./db", embeddings, allow_dangerous_deserialization =True)
    return vectorstore


def get_conversation_chain(
    vectorstore : FAISS, 
    system_message_prompt : SystemMessagePromptTemplate, 
    human_message_prompt : HumanMessagePromptTemplate
) -> ConversationalRetrievalChain:
    """
    Creates a conversational retrieval chain for chat messages.

    Args:
        vectorstore: The vector store for text chunks.
        system_message_prompt: Template for system messages.
        human_message_prompt: Template for human messages.

    Returns:
        ConversationalRetrievalChain: A chain for conversational retrieval.
    """
    n_gpu_layers=30
    n_batch=1500
    llm = LlamaCpp(
        model_path="./localmodels/currentmodel",        
        n_gpu_layers=n_gpu_layers,
        n_batch=n_batch,
        n_ctx=5000,
        f16_kv=True,  # MUST set to True, otherwise you will run into problem after a couple of calls
        verbose=False,
        max_new_tokens=2000,
        repeat_penalty=1.4,
        presence_penalty=0.1,
        stop=["Human:","Human (again):"],
    )

    memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
    conversation_chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=vectorstore.as_retriever(),
        memory=memory,
        combine_docs_chain_kwargs={
            "prompt": ChatPromptTemplate.from_messages(
                [
                    system_message_prompt,
                    human_message_prompt,
                ]
            ),
        },
    )
    return conversation_chain


def handle_userinput(user_question) -> None:
    """
    Handles user input and generates responses based on the conversation chain.

    Args:
        user_question (str): The user's question.
    """
    conv : ConversationalRetrievalChain = st.session_state.conversation

    print(f"""
          
          
          Input keys {conv.input_keys}


            """)

    response = conv.invoke({"question": user_question})
    st.session_state.chat_history = response["chat_history"]

    for i, message in enumerate(st.session_state.chat_history):
        if i % 2 == 0:
            chat_container.markdown(
                user_template.replace("{{MSG}}", message.content),
                unsafe_allow_html=True,
            )
        else:
            chat_container.markdown(
                bot_template.replace("{{MSG}}", message.content), unsafe_allow_html=True
            )


def main() -> None:
    #"""
    #Main function to run the chatbot application.
    #"""

    load_dotenv()

    st.set_page_config(
        page_title="Chat with the Knowledge Base",
        page_icon=":books:",
    )

    #head_container.image("./assets/logo.png", use_container_width=True)
    head_container.write(css, unsafe_allow_html=True)

    head_container.header("Chatta con la Knowledge Base sulla Cyber Sicurezza Automotive")
    head_container.markdown("""Questo software permette di chattare con la Knowledge Base CyberOsservatorio sull'ambito Automotive e ricevere risposte con riferimento alle fonti.""")
    head_container.write("<br>", unsafe_allow_html=True)



    if "vectorstore" not in st.session_state:
        st.session_state.vectorstore = None
    if "conversation" not in st.session_state:
        st.session_state.conversation = None
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = None

    if st.session_state.vectorstore is None:
        st.session_state.vectorstore = get_vectorstore()

    user_question = prompt_container.chat_input("Cosa vuoi chiedere?")#, icon=":material/smart_toy:")
    with st.spinner("Elaborando risposta..."):
        if user_question:
            handle_userinput(user_question)

    sprompt = None
    with open("sprompt_en","r") as fd:
        sprompt = fd.read()
        sprompt += " \n {context} "

    print(f"""
          
          {sprompt}


            """)

    system_message_prompt = SystemMessagePromptTemplate.from_template(sprompt)

    human_message_prompt = HumanMessagePromptTemplate.from_template("{question}")

    
    if st.session_state.conversation is None :
    # create conversation chain
        st.session_state.conversation = get_conversation_chain(
            st.session_state.vectorstore, system_message_prompt, human_message_prompt
        )

    

if __name__ == "__main__":
    main()
