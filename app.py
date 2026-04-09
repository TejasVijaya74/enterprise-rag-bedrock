import streamlit as st
import boto3
import os
from dotenv import load_dotenv

load_dotenv()

# Config
region = os.getenv("AWS_REGION")
knowledge_base_id = os.getenv("KB_ID")
model_arn = os.getenv("MODEL_ARN")

# Bedrock client
client = boto3.client("bedrock-agent-runtime", region_name=region)

st.set_page_config(page_title="Enterprise RAG Q&A", layout="centered")

st.title("📚 Enterprise Knowledge Base Q&A")
st.write("Ask questions from your internal documents.")

question = st.text_input("Enter your question:")

if st.button("Get Answer"):
    if question:
        with st.spinner("Thinking..."):
            response = client.retrieve_and_generate(
                input={"text": question},
                retrieveAndGenerateConfiguration={
                    "type": "KNOWLEDGE_BASE",
                    "knowledgeBaseConfiguration": {
                        "knowledgeBaseId": knowledge_base_id,
                        "modelArn": model_arn,
                    },
                },
            )

            answer = response["output"]["text"]
            st.subheader("Answer:")
            st.write(answer)

            # Citations
            citations = response.get("citations", [])
            if citations:
                st.subheader("Sources:")
                for c in citations:
                    try:
                        uri = c["retrievedReferences"][0]["location"]["s3Location"]["uri"]
                        st.write(f"📄 {uri}")
                    except:
                        pass