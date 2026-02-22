from fastapi import FastAPI, Request
from pydantic import BaseModel
from agent import process_request
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Allow your local React frontend to connect
# Added ["*"] to origins for easier local development if localhost:3000 fails
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class EditRequest(BaseModel):
    query: str

@app.get("/")
def home():
    return {"status": "Video Agent Backend is Running"}

@app.post("/edit")
async def edit_video(request: EditRequest):
    print(f"--- Incoming Request ---")
    print(f"Query: {request.query}") 
    
    try:
        # Call the Gemini Agent
        print("inside try block")
        response = process_request(request.query)
        # LOGIC TO PREVENT REACT CRASH:
        # If Gemini returns a LangChain Message object, extract the text content.
        # This ensures the frontend always gets a STRING.
        if hasattr(response, 'content'):
            return {"result": response.content}
        
        # If it's already a string or something else, return it safely
        return {"result": str(response)}

    except Exception as e:
        print(f"!!! LOGGED ERROR: {e}") 
        # Returning the error message ensures the React "Loading" state stops
        return {"result": f"Error: {str(e)}"}