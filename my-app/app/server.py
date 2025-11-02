import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from langserve import add_routes
from elasticsearch import Elasticsearch
from langchain_community.chat_models import ChatOpenAI, ChatOllama

# Local imports (adjust to your project structure)
from elastic_query_generator.chain import chain as elastic_query_generator_chain

# Load environment variables from .env file if present
load_dotenv()

# Debug print to verify Cloud ID is loaded as expected
print(f"Cloud ID loaded: {repr(os.getenv('CLOUD_ID'))}")

# Read secrets and configuration from environment variables
ELASTIC_PASSWORD = os.getenv("ELASTIC_PASSWORD")
CLOUD_ID = os.getenv("CLOUD_ID")

# Initialize Elasticsearch client (choose basic_auth or api_key as needed)
db = Elasticsearch(
    cloud_id=CLOUD_ID,
    basic_auth=("elastic", ELASTIC_PASSWORD)
)


_model = ChatOllama(model="deepseek-r1:7b")
#
app = FastAPI()

@app.get("/")
async def redirect_root_to_docs() -> RedirectResponse:
    return RedirectResponse("/docs")

# Add LangChain routes
add_routes(app, elastic_query_generator_chain, path="/elastic-query-generator")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
