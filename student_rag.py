"""
Student RAG (Retrieval-Augmented Generation)
---------------------------------------------
Ask natural language questions about students using LangChain + Claude + FAISS.
- Embeddings: HuggingFace all-MiniLM-L6-v2 (local, no API key)
- LLM: Claude claude-sonnet-4-6 (ANTHROPIC_API_KEY)
- Vector store: FAISS (local, in-memory)
- Data: students.json — no backend server needed

Run:
  python student_rag.py

Examples:
  Which students are studying AI?
  Who is the oldest student?
  List all female students in Data Science
  Which city has the most students?
"""

import json
import os
import sys
from pathlib import Path

from langchain_anthropic import ChatAnthropic
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_huggingface import HuggingFaceEmbeddings


DATA_FILE = Path(__file__).parent / "student_fapi" / "students.json"
ENV_FILE = Path(__file__).parent / ".env"
MODEL = "claude-sonnet-4-6"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"


def _load_env():
    """Load API keys from .env if not already set."""
    if not ENV_FILE.exists():
        return
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and value and key not in os.environ:
                os.environ[key] = value


def _build_vectorstore() -> FAISS:
    """Load students.json, embed with Google, store in FAISS."""
    students = json.loads(DATA_FILE.read_text())
    docs = []
    for s in students:
        text = (
            f"Student ID: {s['id']}\n"
            f"Name: {s['name']}\n"
            f"Age: {s['age']}\n"
            f"Course: {s['course']}\n"
            f"Email: {s['email']}\n"
            f"Contact: {s['contact']}\n"
            f"City: {s['city']}\n"
            f"Gender: {s['gender']}"
        )
        docs.append(Document(page_content=text, metadata={"id": s["id"], "name": s["name"]}))

    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    return FAISS.from_documents(docs, embeddings), len(docs)


PROMPT_TEMPLATE = """You are a helpful assistant for a student management system.
Use the student records below to answer the question accurately.
If the answer is not in the records, say "I don't have that information."

Student Records:
{context}

Question: {question}

Answer:"""


def main():
    _load_env()

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY not found in environment or .env file.")
        sys.exit(1)
    if not DATA_FILE.exists():
        print(f"Error: {DATA_FILE} not found.")
        sys.exit(1)

    print("=" * 55)
    print("  Student RAG — Ask anything about students")
    print("=" * 55)
    print("Building vector index with local embeddings...", end=" ", flush=True)

    vectorstore, count = _build_vectorstore()
    retriever = vectorstore.as_retriever(search_kwargs={"k": 5})

    llm = ChatAnthropic(model=MODEL, max_tokens=1024)
    prompt = PromptTemplate(input_variables=["context", "question"], template=PROMPT_TEMPLATE)
    chain = prompt | llm | StrOutputParser()

    print(f"ready. ({count} students indexed)\n")
    print("Examples:")
    print("  Which students are studying AI?")
    print("  Who is the oldest student?")
    print("  List all female students")
    print("  Which city has the most students?")
    print("-" * 55)

    while True:
        try:
            question = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not question:
            continue
        if question.lower() in ("quit", "exit", "bye"):
            print("Goodbye!")
            break

        relevant_docs = retriever.invoke(question)
        context = "\n\n".join(d.page_content for d in relevant_docs)
        result = chain.invoke({"context": context, "question": question})
        print(f"\nAgent: {result}")


if __name__ == "__main__":
    main()
