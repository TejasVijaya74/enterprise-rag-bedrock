import boto3
import os
from dotenv import load_dotenv

load_dotenv()

client = boto3.client(
    service_name="bedrock-runtime",
    region_name=os.getenv("AWS_REGION"),
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
)

response = client.invoke_model(
    modelId="amazon.nova-lite-v1:0",
    body="""{
        "messages": [
            {
                "role": "user",
                "content": [{"text": "Hello, say hi"}]
            }
        ],
        "inferenceConfig": {
            "max_new_tokens": 50
        }
    }"""
)

print(response["body"].read().decode())