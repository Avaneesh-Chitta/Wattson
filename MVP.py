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

load_dotenv()
api_key1 = os.getenv("API_KEY")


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
        return result if result else "Coede executed successfully"
    except Exception:
        return traceback.format_exc()
    

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

agent = create_agent(
    llm,
    tools=[execute_python],
    system_prompt="You are an electrical engineering agent. Use tools when needed"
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
