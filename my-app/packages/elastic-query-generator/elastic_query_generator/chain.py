import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(ROOT_DIR)

from dotenv import load_dotenv 
from elasticsearch import Elasticsearch
from langchain_core.output_parsers import SimpleJsonOutputParser
from langchain_community.chat_models import ChatOllama
from langchain_core.pydantic_v1 import BaseModel
from .elastic_index_info import get_indices_infos
from .prompts import DSL_PROMPT

from elastic_query_generator.elastic_query_generator.chain import chain as elastic_query_generator_chain

# Ensure environment variables are loaded here, as this file is imported first.
load_dotenv()

ELASTIC_PASSWORD = os.getenv("ELASTIC_PASSWORD")
CLOUD_ID = os.getenv("CLOUD_ID")

# Create the client instance
db = Elasticsearch(cloud_id=CLOUD_ID, basic_auth=("elastic", ELASTIC_PASSWORD))

# Specify indices to include
INCLUDE_INDICES = ["customers"]

#_model = ChatOpenAI(temperature=0, model="gpt-4")

_model = ChatOllama(model="deepseek-r1:7b")

chain = (
    {
        "input": lambda x: x["input"],
        "indices_info": lambda _: get_indices_infos(
            db, include_indices=INCLUDE_INDICES
        ),
        "top_k": lambda x: x.get("top_k", 5),
    }
    | DSL_PROMPT
    | _model
    | SimpleJsonOutputParser()
)


# Nicely typed inputs for playground
class ChainInputs(BaseModel):
    input: str
    top_k: int = 5


chain = chain.with_types(input_type=ChainInputs)
