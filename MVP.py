from anthropic import Anthropic
import os
from dotenv import load_dotenv
import getpass
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langchain.tools import tool
import pandapower as pp
from pandapower.networks import case33bw
import io 
import contextlib
import traceback
import concurrent.futures
import json
from langchain_tavily import TavilySearch, TavilyResearch
from langfuse import get_client
from openinference.instrumentation.google_genai import (GoogleGenAIInstrumentor)
from google import genai
from enum import Enum
from pydantic import BaseModel, Field
from google.genai import types



load_dotenv()
client = genai.Client(api_key1 = os.getenv("GEMINI_API_KEY"))
tavily_api = os.getenv("TAVILY")
#COORDINATOR_PROMPT = "You are a research-and-write coordinator. Given a topic, decide what research workers to dispatch and synthesize their outputs into a final answer"
langfuse = get_client()
GoogleGenAIInstrumentor().instrument()
#this is if we were to do tool as a function
#@tool
#def pandapowwer(bus: int ) -> float:
#    """Pandapower tool to access IEEE 33 bus network"""
#    net = case33bw()
#    bus_idx = int(bus)
#    pp.runpp(net)
#    if bus_idx not in net.res_bus.index:
#        raise ValueError(f"Bus {bus_idx} not found in net.res_bus.index")
#    return float(net.res_bus.loc[bus_idx, "vm_pu"])

python_globals = {
    "__builtins__": __builtins__
}

class IntentCategory(str, Enum):
    RESEARCH_ONLY = "research_only"
    SEARCH_ONLY = "search_only"
    SEARCH_THEN_RESEARCH = "search_then_research"

class IntentClassification(BaseModel):
    workflow: IntentCategory = Field(
        description="The workflow required to fulfil user's request"
    )
    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description = "Confidence score between 0 and 1"
    )
    reasoning: str = Field(
        description="Brief explaination for the selected workflow"
    )

def classify_intent(user_message: str) -> IntentClassification:
    prompt = """
    Classify the following user request into one of
    the available workflows:

    1. SEARCH_ONLY
    2. RESEARCH_ONLY
    3. SEARCH_THEN_RESEARCH

    User request:
    {user_message}

    Return the classification with confidence and reasoning.
    """
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema = IntentClassification,
            temperature=0.0
        )
    )
    return IntentClassification.model_validate_json(response.text)

@tool
def write_markdown_file(filename: str, content: str) -> str:
    """
    Utilize this tool to write content into a local markdown file
    Args: 
    Filename: the name of the file could be the intent/summary of the entire process
    Content: The markdown formatted text to write into the file. 
    """
    prompt_name = (
        f"Summarize the {content} in a single word as a name. Focus only on the central idea"
    )
    response = client.models.generate_content(
        model = "gemini-3.5-flash-lite",
        contents= prompt_name,
    )
    file_name = response.content
    with open(file_name, "w") as file:
        file.write(content)
    


@tool
def execute_python(code: str) -> str:
    """
    Execute Python code dynamically.

    Use this tool to explore installed Python libraries,
    inspect APIs, discover network models, perform simulations,
    calculations and generate plots.

    Always print the results that you want returned.
    """
    output = io.StringIO()
    try: 
        with contextlib.redirect_stdout(output):
            exec(code, python_globals)
        result = output.getvalue()
        return result if result else "Code executed successfully"
    except Exception:
        return traceback.format_exc()


@tool
def web_search(query: str) -> str:
    """Search the internet for information
    Use this tool whenever external or current information is required. 
    It is based on intent classification
    """
    s, r, sr=None
    classification = classify_intent(query)
    workflow = classification.workflow
    if workflow == IntentCategory.SEARCH_ONLY:
        s = 1
        try:
            search = TavilySearch(max_results=5, search_depth="basic")
            search_result = search.invoke({"query": query})
            if search_result["result"]:
                search_status = "success"
            else:
                search_status = "no_results"
        except Exception as e:
            status = "error"
            error = str(e)
    elif workflow == IntentCategory.RESEARCH_ONLY:
        r = 1
        try:
            research = TavilyResearch(model="pro", citation_format="numbered", stream=False)
            research_result = research.invoke({"input": query})
            if research_result["status"]:
                research_status = "success"
            else:
                research_status = "no_results"
        except Exception as e:
            status = "error"
            error = str(e)
    elif workflow == IntentCategory.SEARCH_THEN_RESEARCH:
        sr = 1
        try:
            search = TavilySearch(max_results=5, search_depth="basic")
            search_result = search.invoke({query})
            research = TavilyResearch(model="pro", citation_format="numbered", stream=False)
            research_result = research.invoke({query})
            if search_result["results"] and research_result["status"]:
                search_status = "success"
                research_status = "success"
            elif research_result["status"] == None:
                search_status = "success"
                research_status = "no_results"
            else:
                search_status = "no_results"
                research_status = "no_results"
        except Exception as e:
            status = "error"
            error = str(e)
    
    return {
        "workflow": workflow.value,
        "search_status": search_status,
        "research_status": research_status,
        "search_result": search_result,
        "research_result": research_result,
        "error": error 
    }

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

#ORCHESTRATOR
def orchestrator(user_request):
    """
    Job of the orchestrator
    1) Develop plans
    2) Execute tasks
    3) Evaluate results
    4) Modify remaining plan
    5) Repeat until the objective is satisfied or intervention is required
    """
    

def coordinate(topic: str) -> str:
    """Run a full multi-agent pipeline. Returns the final brief + audit trial"""

    #Step 1: Research
    print(f"[Coordinator] dispatching researcher for: {topic}")
    #Combine all the agents as one function now and get back here. 

#Writer Agent
writer_agent = create_agent(
    llm,
    tools=[write_markdown_file],
    system_prompt="You are an electrical engineering agent. Use tools when needed"
)

#Researcher Agent
researcher_agent = create_agent(
    llm,
    tools=[web_search].
    system_prompt = ""
)

#Electrical Engineering Agent
electrical_agent = create_agent(
    llm,
    tools = [execute_python],
    system_prompt=""
)

result = agent.invoke(
    {
        "messages": [
            {
                "role": "user", "content": "What is the voltage of the bus 17 in the IEEE 33 bus."
            }
        ]
    }
)
print(result["messages"][-1].content)
