from langchain_community.document_loaders import TextLoader, Docx2txtLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.chains import RetrievalQA
from langchain_community.llms import HuggingFacePipeline
from langchain.prompts import PromptTemplate
from transformers import pipeline
import re

uploaded = r"d:\chatbot\backend\doc\defect_detection.docx"

def initialize_rag():
    # Load and preprocess documents
    def load_documents(file_paths):
        docs = []
        for path in file_paths:
            if path.endswith(".txt"):
                loader = TextLoader(path)
            elif path.endswith(".docx"):
                loader = Docx2txtLoader(path)
            else:
                print(f"Skipping unsupported file type: {path}")
                continue
            loaded_docs = loader.load()
            for doc in loaded_docs:
                doc.metadata["source"] = path
                doc.metadata["filename"] = path.split("\\")[-1]
            docs.extend(loaded_docs)
        return docs
    
    raw_docs = load_documents([uploaded])

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len,
    )
    documents = text_splitter.split_documents(raw_docs)
    
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-mpnet-base-v2",
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )
    
    vectorstore = FAISS.from_documents(documents, embeddings)
    
    retriever = vectorstore.as_retriever(
        search_type="mmr",
        search_kwargs={"k": 3, "fetch_k": 10, "lambda_mult": 0.6}
    )

    qa_pipeline = pipeline(
        "text2text-generation",
        model="google/flan-t5-large",
        max_length=512,
        temperature=0.3,
        do_sample=False
    )
    llm = HuggingFacePipeline(pipeline=qa_pipeline)

    prompt_template = """You are a helpful and conversational assistant.
If you know the answer from the provided context, give a clear explanation.
If you don't know, politely say you don’t know and suggest rephrasing.

Context: {context}

Question: {question}

Answer:"""

    PROMPT = PromptTemplate(
        template=prompt_template,
        input_variables=["context", "question"]
    )

    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        chain_type_kwargs={"prompt": PROMPT},
        return_source_documents=False
    )

    return qa_chain

qa_chain = initialize_rag()

# Basic intent recognition via keyword-based NLP
def detect_intent(query):
    greetings = ["hi", "hello", "hey", "good morning", "good evening"]
    farewells = ["bye", "goodbye", "see you"]
    thanks = ["thank", "thanks"]

    q = query.lower().strip()
    if any(word in q for word in greetings):
        return "greeting"
    elif any(word in q for word in farewells):
        return "farewell"
    elif any(word in q for word in thanks):
        return "thanks"
    elif re.match(r'^\s*$', q):
        return "empty"
    return "question"

def ask_question(query: str):
    intent = detect_intent(query)

    if intent == "empty":
        return "Please ask something so I can help you."
    elif intent == "greeting":
        return "Hello there! How can I assist you today?"
    elif intent == "farewell":
        return "Goodbye! Have a great day ahead."
    elif intent == "thanks":
        return "You're welcome! Glad I could help."

    try:
        result = qa_chain({"query": query})
        answer = result.get("result", "").strip()
        if not answer or "I don't know" in answer:
            return "I'm not sure about that. Could you rephrase or provide more details?"
        return answer
    except Exception as e:
        return f"Oops, there was an error: {str(e)}"

if __name__ == "__main__":
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            print("Chatbot: Goodbye!")
            break
        response = ask_question(user_input)
        print("Chatbot:", response)
