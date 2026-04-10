# Enterprise Knowledge Base Q&A System
**RAG Implementation using Amazon Bedrock Knowledge Bases**

A production-ready Q&A application that lets employees ask natural language
questions about proprietary company documents and receive accurate,
citation-backed answers — powered by Amazon Bedrock RAG.

## Architecture

User Question → Streamlit UI → Bedrock bedrock-agent-runtime
→ Knowledge Base (Vector Search) → Retrieved Chunks
→ Claude 3 Haiku (LLM) → Grounded Answer + Citations → UI

## AWS Services Used
| Service | Purpose |
|---|---|
| Amazon S3 | Document storage |
| Amazon Bedrock Knowledge Bases | Managed RAG (embed + retrieve) |
| Titan Text Embeddings V2 | Convert text to vectors |
| Amazon S3 Vector Store | Store and search embeddings |
| Claude 3 Haiku | Generate answers from retrieved context |
| Amazon EC2 | Host the Streamlit app |
| IAM | Secure access between services |

## Setup

### Prerequisites
- AWS Account with Bedrock model access enabled
- IAM role `bedrockRAG` with S3, Bedrock, and IAM permissions
- S3 bucket with your document uploaded
- Bedrock Knowledge Base created and synced

### Local Development
```bash
git clone https://github.com/TejasVijaya74/enterprise-rag-bedrock.git
cd enterprise-rag-bedrock

python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env → add your KNOWLEDGE_BASE_ID and AWS_REGION

streamlit run app.py
```

### EC2 Deployment
```bash
# SSH into your EC2 instance
ssh -i your-key.pem ubuntu@YOUR_EC2_IP

# Clone and install
git clone https://github.com/TejasVijaya74/enterprise-rag-bedrock.git
cd enterprise-rag-bedrock
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Set your KB ID
export KNOWLEDGE_BASE_ID=your_kb_id_here
export AWS_REGION=us-east-1

# Run (credentials come from EC2 instance role — no .env needed)
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

### Run as persistent service (systemd)
```bash
sudo nano /etc/systemd/system/ragapp.service
```
Paste:
```ini
[Unit]
Description=Enterprise RAG Streamlit App
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/enterprise-rag-bedrock
Environment="PATH=/home/ubuntu/enterprise-rag-bedrock/venv/bin"
Environment="KNOWLEDGE_BASE_ID=your_kb_id_here"
Environment="AWS_REGION=us-east-1"
ExecStart=/home/ubuntu/enterprise-rag-bedrock/venv/bin/streamlit run app.py --server.port 8501 --server.address 0.0.0.0
Restart=always

[Install]
WantedBy=multi-user.target
```
```bash
sudo systemctl daemon-reload
sudo systemctl enable ragapp
sudo systemctl start ragapp
```

Access at: `http://YOUR_EC2_PUBLIC_IP:8501`

## Before Running — Enable Model Access
AWS Console → Amazon Bedrock → Model access → Request access to:
-  Anthropic Claude 3 Haiku
-  Amazon Titan Text Embeddings V2