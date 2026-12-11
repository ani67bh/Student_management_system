import json, os, sys
from pathlib import Path
from langchain_anthropic import ChatAnthropic
from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate

DATA_FILE = Path(__file__).parent / "student_fapi" / "students.json"
ENV_FILE = Path(__file__).parent / ".env"
MODEL = "claude-sonnet-4-6"

def _load_env():
    if not ENV_FILE.exists():
        return
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            key, _, value = line.partition("=")
            key, value = key.strip(), value.strip().strip('"').strip("'")
            if key and value and key not in os.environ:
                os.environ[key] = value

def _load_documents():
    students = json.loads(DATA_FILE.read_text())
    docs = []
    for s in students:
        text = (f"Student ID: {s['id']}\nName: {s['name']}\nAge: {s['age']}\n"
                f"Course: {s['course']}\nEmail: {s['email']}\nContact: {s['contact']}\n"
                f"City: {s['city']}\nGender: {s['gender']}")
        docs.append(Document(page_content=text, metadata={"id": s["id"], "name": s["name"]}))
    return docs

PROMPT = """You are a helpful assistant for a student management system.
Use the student records below to answer the question accurately.
If the answer is not in the records, say "I don't have that information."

Student Records:
{context}

Question: {question}

Answer:"""

def main():
    _load_env()
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY not found."); sys.exit(1)
    if not DATA_FILE.exists():
        print(f"Error: {DATA_FILE} not found."); sys.exit(1)

    print("=" * 55)
    print("  Student RAG - Ask anything about students")
    print("=" * 55)
    print("Loading student data...", end=" ", flush=True)

    docs = _load_documents()
    retriever = BM25Retriever.from_documents(docs, k=5)
    llm = ChatAnthropic(model=MODEL, max_tokens=1024)
    prompt = PromptTemplate(input_variables=["context", "question"], template=PROMPT)
    chain = prompt | llm | StrOutputParser()

    print(f"ready. ({len(docs)} students indexed)\n")
    print("Examples:\n  Which students are studying AI?\n  Who is the oldest student?")
    print("  List all female students\n  Which city has the most students?")
    print("-" * 55)

    while True:
        try:
            question = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!"); break
        if not question:
            continue
        if question.lower() in ("quit", "exit", "bye"):
            print("Goodbye!"); break
        relevant_docs = retriever.invoke(question)
        context = "\n\n".join(d.page_content for d in relevant_docs)
        result = chain.invoke({"context": context, "question": question})
        print(f"\nAgent: {result}")

if __name__ == "__main__":
    main()
