import os 
import json 
import glob 
from dotenv import load_dotenv
import google.generativeai as genai 
import chromadb 
from chromadb.utils import embedding_functions 
from langChain.text_splitter import RecursiveCharacterTextSplitter 
from pypdf import PdfReader 

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

#--------------Configuration--------------------
DATA_DIR = "data"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50 
TOP_K = 3 
CONFIDENCE_THRESHOLD = 0.4 
SENSITIVE_KEYWORDS = ["billing", "refund", "legal", "account suspension"]


#--------------Embedding function using Gemini ------------------
class GeminiEmbeddingFunction(embedding_functions.EmbeddingFunction):
    def __call__(self, input):
        if isinstance(input, str):
            input = [input]
        response = genai.embed_content(model="models/embedding-004", content=input)
        return response["embedding"]
embed_fn = GeminiEmbeddingFunction()


#---------------Vector Database -------------------------- 
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(
    name="support_kb",
    embedding_function=embed_fn,
    metadata={"hnsw:space": "cosine"}
)



#----------------Document Loading & Chunking--------------------
def load_documents():
    docs = []
    for filepath in glob.glob(f"{DATA_DIR}/*"):
        if filepath.endswith(".pdf"):
            reader = PdfReader(filepath)
            text = "".join(page.extract_text() for page in reader.pages)
        else:
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()

        docs.append({"source": os.path.basename(filepath), "text": text})
    return docs 



def chunk_documents(docs):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )
    chunks=[]
    for doc in docs:
        for i, chunk in enumerate(splitter.split_text(doc["text"])):
            chunks.append({
                "text": chunk,
                "metadata": {"source": doc["source"], "chunk_index": i}
            })
    return chunks 



def ingest_knowledge_base():
    if collection.count() > 0:
        print("Knowledge base already ingested.")
        return
    docs = load_documents()
    chunks = chunk_documents(docs)
    for i, chunk in enumerate(chunks):
        collection.add(
            ids=[f"chunk_{i}"],
            documents=[chunk["text"]],
            metadatas=[chunk["metadata"]]
        )
    print(f"Ingested {len(chunks)} chunks.")


#--------------------Retrieval--------------------------
def retrieve(query, top_k=TOP_K):
    results = collection.query(query_texts=[query], n_results=top_k)
    if not results["documents"]:
        return []
    items=[]
    for i in range(len(results["documents"][0])):
        items.append({
            "text": results["documents"][0][i],
            "source": results["metadatas"][0][i]["source"],
            "score": 1.0 - results["distances"][0][i] # Chroma returns distance (cosine)
        })
    return items 


#--------------------Persona Classification-----------------
def classify_persona(message):
    schema={
        "type": "OBJECT",
        "properties":{
            "persona":{
                "type": "STRING",
                "enum":["Technical Expert", "Frustrated User", "Business Executive"]
            },
            "confidence":{"type":"NUMBER"},
            "reasoning":{"type":"STRING"}
        },
        "required": ["persona", "confidence", "reasoning"]
    }
    prompt = (
        "Classify the user's support message into one of three personas:\n"
        "- Technical Expert: uses jargon, asks about APIs, code, logs.\n"
        "- Frustrated User: emotional, urgent, complains.\n"
        "- Business Executive: focused on business impact, timelines, brevity.\n"
        "Returns JSON with 'persona', 'confidence', 'reasoning'."
    )
    response=genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        generation_config={"response_mime_type": "application/json", "response_schema":schema}
    ).generate_content(prompt + "\n\nUser: " + message)
    return json.loads(reponse.text)


#--------------------Escalation Check---------------------
def should_escalate(query, persona, context_chunks, conversation_history=None):
    # 1. Low confidence
    if not context_chunks or max(c["score"] for c in context_chunks) < CONFIDENCE_THRESHOLD:
        return True, "Low retrieval confidence"
    # 2. Sensitive topics
    if any(kw in query.lower() for kw in SENSITIVE_KEYWORDS):
        return True, "Sensitive topic detected"
    # 3. Frustrated after multiple interactions (simplified: if persona is Frustrated and we have history)
    # We won't track history in minimal version; you can extend.
    return False, None


#------------------Generate Handoff Summary---------------------------
def handoff_summary(query, persona, context_chunks, attempted_steps=None):
    return {
        "persona": persona["persona"],
        "issue": query[:100] + "...",
        "documents_used": [c["source"] for c in context_chunks],
        "attempted_steps": attempted_steps or [],
        "recommendation": "Review logs and contact user directly."
    }



# ----- Adaptive Response Generation -----
def generate_response(query, persona, context_chunks):
    # Check escalation first
    escalate, reason = should_escalate(query, persona, context_chunks)
    if escalate:
        summary = handoff_summary(query, persona, context_chunks)
        return {
            "escalated": True,
            "response": "I apologize, but I cannot resolve this with available information. I am escalating to a human support specialist.",
            "handoff_summary": json.dumps(summary, indent=2),
            "reason": reason
        }

    # Persona-specific instructions
    instructions = {
        "Technical Expert": (
            "You are a Senior Systems Engineer. Provide root‑cause analysis, step‑by‑step troubleshooting, "
            "and precise technical details (API endpoints, configuration, logs). Use the provided context only."
        ),
        "Frustrated User": (
            "You are an empathetic Customer Care Specialist. Begin with validation, use simple language, "
            "list clear action steps, and avoid jargon. Be reassuring and action‑oriented."
        ),
        "Business Executive": (
            "You are a Client Relations Director. Be concise, focus on business impact, estimated resolution time, "
            "and avoid technical jargon. Provide direct answers."
        )
    }
    context_text = "\n\n".join(f"Source: {c['source']}\n{c['text']}" for c in context_chunks)
    system_prompt = (
        f"{instructions[persona['persona']]}\n\n"
        "CRITICAL: Base your response ONLY on the provided context. Do not hallucinate.\n\n"
        f"Context:\n{context_text}"
    )

    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        system_instruction=system_prompt
    )
    response = model.generate_content(query)
    return {
        "escalated": False,
        "response": response.text,
        "handoff_summary": None
    }


#--------------------CLI Main Loop-------------------------
def main():
    print("Customer Support Agent (type 'exit' to quit)")
    ingest_knowledge_base()

    while True:
        user_msg = input("\nYou: ").strip()
        if user_msg.lower() in ("exit", "quit"):
            break

        # Classify
        persona = classify_persona(user_msg)
        print(f"\n[Persona] {persona['persona']} (confidence: {persona['confidence']:.2f})")

        # Retrieve
        chunks = retrieve(user_msg)
        if chunks:
            print("[Sources] " + ", ".join(c["source"] for c in chunks))
        else:
            print("[Sources] No relevant documents found.")

        # Generate response (with escalation check inside)
        result = generate_response(user_msg, persona, chunks)
        print(f"\n[Response] {result['response']}")
        if result["escalated"]:
            print("[Escalation] YES - " + result.get("reason", ""))
            print("[Handoff Summary]\n" + result["handoff_summary"])
        else:
            print("[Escalation] NO")

if __name__ == "__main__":
    main()


    

