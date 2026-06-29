# Building a Persona-Adaptive Customer Support Agent: 
build an intelligent customer support agent capable of adapting its responses based on the customer persona. 

The system should automatically identify the type of the customer interacting with it, retrieve information from knowledge base. generate an appropriate response in a suitable tone, and escalate the conversation to human support representative when necessary.


# 1. Objective

Build a working AI-powered support agnet:
* Detects customer persona from incoming messages
* Supports latest Three personas:
    - Technical Expert
    - Frustrated User
    - Bussiness Executive
* Retrives relevant information from a knowledge base
* Adapts response style and tone according to the detected persona
* Generates grounded responses using retrieved content
* Escalates conversations to a human support agent when appropriate
* Provides a structured handoff summary during escalation
* Runs end-to-end through a command-line interface or web UI


## Core System Workflow

[User Message] ──> [Persona Classifier] ──> [Persona Tag: Tech/Frustrated/Exec]
                        	│
                        	▼
                [Vector Database] ──> [Cosine Similarity Search] ──> [Top-K Chunks]
                        	│
                        	▼
                     [Adaptive Prompt Engine] ──> (Retrieval Quality Check)
                        │                              │
                        │ (Sufficient Info Found)      │ (Confidence Low /Sensitive Issue)
                        ▼                              ▼
             [Generate Adaptive Response]        	 	[Escalate to Human Agent]
                                                          		 	│
                                                           			▼
                                                			[Generate Handoff JSON]

# 2. Knowledge Base Requirements

You must create and include a customer support knowledge base consisting of:
- 10-20 support articles, FAQs, troubleshooting, or policy documents.
- Documents may be PDF, TXT, DOCX, or Markdown
- At least one document must be PDF
- Contest should be realistic and meaningful
- Documents must be committed under a `/data` or `/docs` directory

Example domains:
* Saas Product Support
* E-commerce support
* IT Helpdesk
* Cloud services
* Telecom Support


# 3. Technical Requirements
To ensure a smooth setup, install the following required languages, libraries, and frameworks.

## 3.1 System Requirements
•	Operating System: Windows 10/11, macOS, or Linux
•	Language: Python 3.11 or higher
•	API Credentials: Google Gemini API Key

## 3.2 Python Library Dependencies

Create a virtual environment and install the following core packages:

-------------------------------------------------------------------------------
Library	      | Version	| Purpose                                             |
google-genai  |>=0.1.0	| Official Google SDK for Gemini LLMs and Embeddings  |
streamlit	  |>=1.30.0	| Interactive Chat Web UI                             |
chromadb 	  |>=0.4.0	| Local Vector Database for index retrieval           |
(or faiss-cpu)|         |                                                     |
langchain	  |>=0.1.0	| Document chunking and orchestrating helper utilities|
pypdf	      |>=3.0.0	| Native PDF reading and parsing capabilities         |
python-dotenv |>=1.0.0	| Environment variable management for API keys        |
-------------------------------------------------------------------------------

## 3.3 Persona Detection
The system must classify users into one of the following personas:

## 3.3.1 Technical Expert
Characteristics:
* Uses technical terminology
* Requests logs, APIs, configurations
* Wants detailed explanations

Example: 
"Can you explain the API authentication failure and provide error details?"


## 3.3.2 Frustrated User
Characteristics:
* Emotional language
* Repeated complaints
* Urgent requests

Example:
"I've tried everything and nothing works!"

## 3.3.3 Business Executive
Characteristics:
* Outcome-focused
* Interested in business impact
* Prefers concise communication.

Example:
"How does this issue impact operations and when will it be resolved"


## 3.4 Knowledge Base Retrieval
Implement a Retrieval-Augmented Generation (RAG) pipeline.

The system must:
* Load support documents
* Chunk documents appropriately
* Generate embeddings
* Store embeddings in a vector database
* Retrieve top-k relevant chunks based on user queries

Chunk metadata should include:
* Source document
* Page number or section name 

## 3.5 Adaptive Response Generation
The response tone must change according to the detected persona.

# 3.5.1 Technical Expert
Response style:
* Detailed
* Technical
* Includes root cause analysis
* Step-by-step troubleshooting

# 3.5.2 Frustrated User
Response style:
* Empathetic
* Simple language
* Reassuring
* Action-oriented

# 3.5.3 Business Executive
Response style:
* Concise
* Impact-focused
* Minimal technical jargon
* Includes estimated resolution guidance

note: Response must be generated only from retrieved knowledge base content.The model should not hallucinate information.

# 3.6 Escalation Logic
The system must escalate conversations when:
* No relevant information is found
* Retrieval confidence is low
* User remains dissatisfied after multiple interactions.
* Billing, legal, or account-sensitive issues arise
* The issue cannot be resolved using available documents.

# 3.7 Human handoff summary
when escalation occurs, generate a structured summary containing:
-> Detected persona 
-> User issue summary
-> Conversations history
-> Retrieved documents used
-> Actions already attempted
-> Recommended next steps

Example:
{
    "person": "Frustrated User",
    "issue": "Unable to reset password",
    "documents_used" :["password_reset_guide.pdf"],
    "attempted_steps": ["Password reset", "Browser cache clear"],
    "recommendation": "Investigate account lock status"
}


# 3.8 User Interface

At minimum:
* Interactive command-line chatbot
Bonus:
* Streamlit UI
* Gradio UI
* Chat-style interface

The interface must display:
* User message
* Detected persona
* Retrieved sources
* Generated response
* Escalation status


# 4. Suggested Tech Stack

You may choose your own stack, but the following is recommended.

## Backend
- Python 3.11+
- FastAPI (optional)

## LLM
Choose one:
- OpenAI GPT-4o / GPT-5
- Google Gemini
- Anthropic Claude
- Ollama (Local LLM)

## Agent Framework
Choose one:
- LangChain
- LangGraph
- LlamaIndex

## Embedding Models
Choose one:
- OpenAI Embeddings
- Gemini Embeddings
- Sentence Transformers
- BGE Embeddings

## Vector Database
Choose one:
- FAISS
- ChromaDB
- Qdrant
- Pinecone

## UI
Choose one:
- Streamlit
- Gradio
- CLI

## Storage (Optional)
- SQLite
- PostgreSQL
- Redis


# 5. Project Structure

A clean repository structure makes code maintenance easy and modular. Organize your repository as follows:

customer-support-agent/
│
├── data/
│   ├── api_troubleshooting.md
│   ├── billing_policy.txt
│   └── password_reset_guide.pdf   <-- (Required PDF Document)
│
├── src/
│   ├── __init__.py
│   ├── config.py           <-- App configuration and thresholds
│   ├── classifier.py       <-- Persona detection logic
│   ├── rag_pipeline.py     <-- Chunker, Vector DB creator, and Retriever
│   ├── generator.py        <-- Persona-based prompt compiler and LLM Caller
│   └── escalator.py        <-- Confidence thresholds & escalation handoff generator
│
├── app.py                  <-- Main Streamlit / Gradio Web UI
├── requirements.txt        <-- List of pip packages
├── .env                    <-- Local secret variables (Git-ignored)
└── README.md               <-- Setup instructions & architectural diagram

# 6. Step-by-Step Implementation Guide

This project is broken down into five core architectural milestones.

## Step 1: Environment and Knowledge Base Preparation
First, set up your development workspace and gather your document files.
1.	Configure `.env`: Store your Gemini API key inside a `.env` file at the root level:
GEMINI_API_KEY="your_actual_gemini_api_key_here"

2.	Generate Knowledge Base Documents: Write or obtain 10–20 realistic help desk articles. Populate the `data/` directory with plain text files (`.txt`), markdown explanations (`.md`), and at least one instructional PDF (`.pdf`) covering password recoveries, API authentications, and payment pathways.

## Step 2: Customer Persona Classification
When a message arrives, we pass it to a lightweight prompt designed to run classification.

•	How it works: The user's query is analyzed by Gemini using a structured output layout. We instruct the model to return a strict JSON payload indicating the matched persona alongside a justification.

•	Mathematical Context: To understand how users form patterns, you can conceptually visualize their text as a high-dimensional vector. The classification stage maps the conversational semantic footprint of the text into discrete classes:$$\text{Persona} \in \{\text{"Technical Expert"}, \text{"Frustrated User"}, \text{"Business Executive"}\}$$

## Step 3: Designing and Building the RAG Pipeline
To prevent hallucinations, the model must only answer using factual documents from our 
`/data` folder. A Retrieval-Augmented Generation (RAG) system solves this by retrieving relevant document snippets and injecting them into the LLM's prompt context. Here is a granular, step-by-step breakdown of how to build this pipeline:

# 1. Document Ingestion & Parsing

Your raw customer support data resides in files with different formats (such as `.txt`, .`md`, and `.pdf`). Before processable text chunks can be constructed, these files must be parsed:

•	Plain Text and Markdown (`.txt`, `.md`): These files can be opened and read natively using standard Python file operations:

with open("data/api_troubleshooting.md", "r", encoding="utf-8") as f:
text = f.read()

•	PDF Documents (`.pdf`): PDFs store text using complex geometric layouts. You must use a library like `pypdf` to extract text page-by-page:

	from pypdf  import pdfReader
	reader = PdfReader(“data/password_rest_guide.pdf”)
	pdf_text = “”
	for page in reader.pages:
		pdf_text += page.extract_text() + “\n”

# 2. Strategic Document Chunking

LLMs have context window constraints and processing large documents as a single block is inefficient. Therefore, parsed text must be broken down into smaller, readable pieces called chunks:

• Chunk Size: This is the character length of each individual block (e.g., $500$ characters). It should be small enough to stay focused on a single topic, but large enough to contain complete, meaningful thoughts.

• Chunk Overlap: This refers to the number of characters shared between adjacent chunks (e.g., $50$ characters). Maintaining an overlap prevents critical context (such as an API endpoint or password reset step) from being sliced in half across chunk boundaries.

• Splitting Algorithm: We use a `RecursiveCharacterTextSplitter`. This algorithm attempts to split text using natural separators in order of importance—paragraphs (`\n\n`), sentences (`\n`), words (` `), and finally individual characters (`""`)—guaranteeing that paragraphs and sentences remain intact where possible.

# 3. Vector Embedding Generation

Computers do not natively understand semantic language. To represent meaning mathematically, we convert each text chunk into a dense vector embedding using Gemini's state-of-the-art text-embedding-004 model.

• An embedding is a list of floating-point numbers (usually 768 dimensions) representing the semantic footprint of a text block.

• Two sentences with similar meanings (e.g., "How do I change my credentials?" and "Where is the password reset page?") will produce vectors that are positioned close to each other in vector space, even if they share zero identical words.

# 4. Setting Up the Local Vector Database (ChromaDB)

Instead of searching through a traditional relational table or text files, we index these embeddings in a specialized Vector Store like ChromaDB:
• ChromaDB stores your text chunks, their generated mathematical embeddings, and associated metadata (e.g., source file name, page number) together.
• In-Memory vs. Persistent DB: During testing, we can initialize Chroma in memory, but for production systems, we configure a persistent local folder (e.g., `./chroma_db`) to prevent re-indexing the files during every session.

# 5. Executing Semantic Similarity Search

When a customer submits a support query,the RAG system performs a real-time vector search:

1. Embed the Query: The user's query $Q$ is converted into an embedding vector using the exact same `text-embedding-004` model.

2. Distance Calculation: The database calculates the similarity score between the query vector $Q$ and all indexed document chunk vectors $D$ using Cosine Similarity:$$\text{Similarity}(Q, D) = \frac{Q \cdot D}{\|Q\| \|D\|}$$

3. K-Nearest Neighbors Retrieval: The database filters and returns the top-$k$ (typically $k=3$) document chunks that yield the highest similarity scores, along with their metadata. This matched context is then passed to the Persona-Adaptive Generator.

## Step 4: Persona-Adaptive Generator

Now, combine the user's input, the classified persona, and the retrieved document chunks inside an custom instructions system prompt.

• Technical Expert Template: Instruct the LLM to give granular, systematic details, code parameters, step-by-step logs, and architectural diagnostics.
• Frustrated User Template: Instruct the LLM to begin with clear, empathetic validation ("I understand how inconvenient this is..."), use bulleted actions, and avoid long-winded technical jargon.
• Business Executive Template: Instruct the LLM to provide a direct answer, a timeline for resolution, operational impact details, and minimal technical explanations.

## Step 5: Escalation Check and Human Handoff

If the agent cannot safely solve the query, it must flag the conversation for human intervention.

• Escalation Triggers: 
1. Low Retrieval Confidence: If the top retrieved document score falls below a threshold (e.g., Cosine Similarity $< 0.45$).
2. Sensitive Topics: If the classification engine detects billing, refund demands, legal concerns, or account modifications.
3. Repeated Frustration: If sentiment metrics show unresolved frustration over several consecutive turns.

• Handoff Output: Generate a highly structured JSON report containing a summary of the customer's issue, attempted troubleshooting configurations, and recommendations for the human responder.



# 6. Testing Your Implementation

Verification Scenarios

Test your agent with these five standard input scenarios to ensure your logic works correctly:

--------------------------------------------------------------------------------------
S.No|	User Message	      | Expected Persona  | Expected Behavior               |
1	|"Where is the guide to   |                   | Empathize with their trouble,   | 
    |clear cookies? It's been |                   | validate the inconvenience,     |
    | an hour and nothing is  |  Frustrated User  | and list clear, simple          | 
    | loading on your         |                   | troubleshooting steps.          |
    | interface!"	          |	                  |                                 |
2	| "What are the header    |  Technical Expert | Output code blocks, detailed    |
    | parameter requirements  |                   |  parameters, and raw            |
    | for your bearer token   |                   | HTTP header details.            |
    | auth implementation?"	  | 	              |                                 |
3	| "Our operational uptime |Business Executive | Keep it highly professional,    |
    | is decreasing. We need  |                   | short, and focused on           |
    | a timeline of when      |                   | estimated resolution times and  |
    | billing disputes are    |                   | business impacts.               | 
    | resolved."		      |                   |                                 | 
4	| " i am experiencing an  |                   | Retrieve relevant documentation |
    | issue with your database| Technical Expert  | and outline step-by-step        |
    | integration that's      |                   | resolution pathways.            |
    | causing internal        |                   |                                 |
    | errors."                |	                  |                                 |	  
5	| "My billing statement   | Frustrated User   | Trigger Escalation: Detect      | 
    | has unexpected duplicate|                   | billing sensitivity and generate| 
    | charges. I demand an    |                   | a structured human handoff JSON.|
    | immediate refund!"      |                   |                                 |	
-------------------------------------------------------------------------------------


# 7. Performance Optimization Tips
1. Exponential Backoff: When building your interactive UI loop, wrap LLM calls in a retry handler to manage API rate limits:

import time
import random
def call_gemini_with_backoff(func, *args, max_retries=5, **kwargs):
    for attempt in range(max_retries):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            if attempt == max_retries - 1:
                raise e
            sleep_time = (2 ** attempt) + random.uniform(0, 1)
            time.sleep(sleep_time)

2. Keep Embeddings Local: For production workloads, generate and save the document index locally first. Do not regenerate the embedding index inside every chat turn. Only load and query the persistent database at runtime.


# 8. Screen Recording Requirements
Your recording (3–8 minutes) must show:
1. Project structure overview
2. Knowledge base ingestion process
3. Persona detection examples
4. Retrieval process
5. Responses for all three personas
6. At least 5 different user queries
7. Escalation scenario demonstration
8. Human handoff summary generation
9. Explanation of one technical design decision


# 9. Bonus Features (Optional)

Additional credit may be awarded for:
1. Sentiment analysis
2. Multi-turn conversation memory
3. LangGraph workflow implementation
4. Agentic architecture with multiple agents
5. Feedback collection system
6. Confidence scoring
7. Dashboard with analytics
8. Human approval workflow


# 10. Submission

You must submit all of the following.

1. GitHub Repository: Public repository with source code and documentation
2. README.md: Detailed setup and architecture explanation
3. Knowledge Base Documents: Support documents used for retrieval
4. Screen Recording: 3–8 minute demo video
