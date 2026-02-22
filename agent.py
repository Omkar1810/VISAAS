
# import os
# from dotenv import load_dotenv
# from typing import Annotated
# from tools import cut_video, get_video_info
# os.environ["GOOGLE_API_VERSION"] = "v1"

# from langchain_google_genai import ChatGoogleGenerativeAI
# from langchain.tools import tool
# from langgraph.prebuilt import create_react_agent  # <--- The AgentExecutor replacement


# # GOOGLE_API_KEY = "AIzaSyCSuTPOjHkmHhUUSgNg6FOOVYSGJORjdgk"
# GOOGLE_API_KEY = "AIzaSyAZSa5FZVW8LZ3mYzxaBJotHPE6LsoFC5I"

# # 1. Setup Environment & Tools
# """load_dotenv()
# GOOGLE_API_KEY = "yCPUo384Dyg2z5xXyGi209gX4sz5s7uoWI"""


# @tool
# def cut_video(video_path: str, start_time: str, end_time: str) -> str:
#     """Cuts a video file from start_time to end_time."""
#     return f"Successfully cut video from {start_time} to {end_time}"

# @tool
# def get_video_info(video_path: str) -> str:
#     """Retrieves metadata and information about a video file."""
#     return f"Info for {video_path}: Duration 5 mins, Format MP4"

# tools = [cut_video, get_video_info]

# # 2. LLM Setup
# llm = ChatGoogleGenerativeAI(
#     model="gemini-2.5-flash",
#     temperature=0.3,
#     google_api_key=GOOGLE_API_KEY
# )

# # 3. Create the LangGraph Agent (Replacing AgentExecutor)
# # No need for manual prompt templates or 'create_tool_calling_agent'
# # State management and loops are handled automatically here.
# video_agent = create_react_agent(
#     model=llm,
#     tools=tools,
#     prompt="You are a helpful video editing assistant." # System prompt
# )

# # 4. Public Function
# def process_request(user_input: str):
#     # LangGraph returns the full state (list of messages)
#     response = video_agent.invoke({"messages": [("human", user_input)]})
#     print("RESPONSE from Google API" + response)
#     # The final answer is the content of the last message in the state
#     return response["messages"][-1].content

# # Test it
# if __name__ == "__main__":
#     print(process_request("Can you tell me the info for 'movie.mp4'?"))

import os
import time
from tools import cut_video, get_video_info
from langchain_google_genai import ChatGoogleGenerativeAI
#from langchain_openai import ChatOpenAI
from langchain_classic.agents import AgentExecutor
from langchain_classic.agents import create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate
from tenacity import retry, stop_after_attempt, wait_exponential
GOOGLE_API_KEY = "AIzaSyCSuTPOjHkmHhUUSgNg6FOOVYSGJORjdgk" #OMKAR API KEY
#GOOGLE_API_KEY = "AIzaSyAZSa5FZVW8LZ3mYzxaBJotHPE6LsoFC5I" #SAMEER API KEY

# 1. Tools
tools = [cut_video, get_video_info]

# 2. LLM
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.3,
    google_api_key=GOOGLE_API_KEY,
    max_retries=1
)

# 3. Prompt
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful video editing assistant. The cut_video tool accepts input for start_time and end_time in bare integers without any other characters,so if user inserts seconds or s or any other special ways to denote you'll have to convert in bare integers."),

    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

# 4. Agent + Executor
agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True,max_iterations=1)

@retry(
    # Wait 2^x * 1 second between retries, up to 10 seconds max
    wait=wait_exponential(multiplier=1, min=2, max=10), 
    # Stop trying after 5 failed attempts
    stop=stop_after_attempt(5) 
)
def execute_with_backoff(user_input: str):
    """Executes the agent and retries if a 429 error occurs."""
    # Mandatory Throttling: Wait 1 second before starting any request
    # This prevents 'burst' traffic that triggers rate limits
    time.sleep(1) 
    
    return agent_executor.invoke({"input": user_input})

# 5. Public function
#def process_request(user_input: str) -> str:
 #   response = agent_executor.invoke({"input": user_input})
  #  print("response from LLM : " , response)
   # return response["output"]
def process_request(user_input: str) -> str:
    try:
        print(f"Processing request with throttling...")
        response = execute_with_backoff(user_input)
        return response["output"]
    except Exception as e:
        # If all 5 retries fail, return a clean error message to the frontend
        return f"System is currently over loaded. Please try again in a moment. (Error: {str(e)})"
if __name__ == "__main__":
    print(process_request("Can you tell me the info for 'movie.mp4'?"))