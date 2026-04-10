import streamlit as st
import boto3
from botocore.exceptions import ClientError, NoCredentialsError
import os
from dotenv import load_dotenv

# Load environment variables (local dev only; EC2 uses instance role) 
load_dotenv()

# Configuration
KNOWLEDGE_BASE_ID = os.getenv("KNOWLEDGE_BASE_ID", "YOUR_KB_ID_HERE")
AWS_REGION        = os.getenv("AWS_REGION", "us-east-1")

# Claude 3 Haiku — fast and cost-effective for Q&A
MODEL_ARN = (
    f"arn:aws:bedrock:{AWS_REGION}::foundation-model/"
    "anthropic.claude-3-haiku-20240307-v1:0"
)

# Bedrock client (uses EC2 instance role automatically on EC2)
def get_bedrock_client():
    return boto3.client("bedrock-agent-runtime", region_name=AWS_REGION)

# RAG Query
def query_knowledge_base(question: str) -> dict:
    """Query Bedrock Knowledge Base and return answer + source citations."""
    client = get_bedrock_client()

    response = client.retrieve_and_generate(
        input={"text": question},
        retrieveAndGenerateConfiguration={
            "type": "KNOWLEDGE_BASE",
            "knowledgeBaseConfiguration": {
                "knowledgeBaseId": KNOWLEDGE_BASE_ID,
                "modelArn": MODEL_ARN,
                "retrievalConfiguration": {
                    "vectorSearchConfiguration": {
                        "numberOfResults": 5  # retrieve top 5 chunks
                    }
                },
            },
        },
    )

    answer = response["output"]["text"]

    # Extract source citations
    citations = []
    for citation in response.get("citations", []):
        for ref in citation.get("retrievedReferences", []):
            content = ref.get("content", {}).get("text", "")
            location = (
                ref.get("location", {})
                   .get("s3Location", {})
                   .get("uri", "Source document")
            )
            if content:
                citations.append({
                    "excerpt": content[:400] + ("..." if len(content) > 400 else ""),
                    "source": location
                })

    return {"answer": answer, "citations": citations}

# Page Config
st.set_page_config(
    page_title="Enterprise Knowledge Base Q&A",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Sidebar 
with st.sidebar:
    st.title("System Info")
    st.markdown("**Powered by:**")
    st.markdown("- Amazon Bedrock Knowledge Bases")
    st.markdown("- Claude 3 Haiku (LLM)")
    st.markdown("- Titan Text Embeddings V2")
    st.markdown("- Amazon S3 Vector Store")
    st.divider()
    st.markdown("**How it works:**")
    st.markdown(
        "1. Your question is embedded into a vector\n"
        "2. Similar chunks are retrieved from the Knowledge Base\n"
        "3. Claude generates an answer grounded in those chunks\n"
        "4. Sources are shown for transparency"
    )
    st.divider()
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# Main UI 
st.title("Enterprise Knowledge Base Q&A")
st.markdown(
    "Ask any question about company policies and internal documents. "
    "Answers are grounded in your private knowledge base — no hallucinations."
)
st.divider()

# Validate KB ID is configured
if KNOWLEDGE_BASE_ID == "YOUR_KB_ID_HERE":
    st.error(
        " **Knowledge Base ID not configured.** "
        "Set the `KNOWLEDGE_BASE_ID` environment variable or update `app.py`."
    )
    st.stop()

# Chat History 
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("citations"):
            with st.expander(f" Sources ({len(msg['citations'])} found)"):
                for i, cite in enumerate(msg["citations"], 1):
                    st.markdown(f"**Source {i}** — `{cite['source']}`")
                    st.caption(cite["excerpt"])

# Chat Input
if prompt := st.chat_input("Ask a question about company policies..."):

    # Display user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Query Bedrock and display response
    with st.chat_message("assistant"):
        with st.spinner(" Searching knowledge base..."):
            try:
                result = query_knowledge_base(prompt)
                answer    = result["answer"]
                citations = result["citations"]

                st.markdown(answer)

                if citations:
                    with st.expander(f" Sources ({len(citations)} found)"):
                        for i, cite in enumerate(citations, 1):
                            st.markdown(f"**Source {i}** — `{cite['source']}`")
                            st.caption(cite["excerpt"])

                st.session_state.messages.append({
                    "role":      "assistant",
                    "content":   answer,
                    "citations": citations
                })

            except NoCredentialsError:
                st.error(
                    " **AWS credentials not found.**\n\n"
                    "On EC2: Attach the `bedrockRAG` IAM role to your instance.\n"
                    "Locally: Run `aws configure` or set credentials in `.env`."
                )
            except ClientError as e:
                code = e.response["Error"]["Code"]
                msg  = e.response["Error"]["Message"]
                if code == "AccessDeniedException":
                    st.error(
                        f" **Access Denied:** {msg}\n\n"
                        "Check that your IAM role has `AmazonBedrockFullAccess` "
                        "and that the model is enabled in Bedrock → Model access."
                    )
                elif code == "ResourceNotFoundException":
                    st.error(
                        f" **Knowledge Base not found:** {msg}\n\n"
                        "Verify `KNOWLEDGE_BASE_ID` and `AWS_REGION` are correct."
                    )
                else:
                    st.error(f" **AWS Error ({code}):** {msg}")
            except Exception as e:
                st.error(f" **Unexpected error:** {str(e)}")