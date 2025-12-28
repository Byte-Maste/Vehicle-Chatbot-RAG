
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
import numpy as np
import os
import pickle
import json
import uuid
import voyageai
from sklearn.metrics.pairwise import cosine_similarity
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional, Dict, Any
from datetime import datetime

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables
vo = None
df = None
doc_embeddings = None
HISTORY_FILE = "chat_sessions.json"

@app.on_event("startup")
async def startup_event():
    global vo, df, doc_embeddings
    
    # 1. Setup VoyageAI
    api_key = os.getenv("VOYAGE_API_KEY")
    if not api_key:
        raise RuntimeError("VOYAGE_API_KEY not found in .env")
    vo = voyageai.Client(api_key=api_key)

    # 2. Load Embeddings
    if not os.path.exists('embeddings.pkl'):
        raise RuntimeError("'embeddings.pkl' not found. Run generate_embeddings.py first.")
    
    with open('embeddings.pkl', 'rb') as f:
        data = pickle.load(f)
        df = data['df']
        doc_embeddings = data['embeddings']
    print("Backend: Embeddings and Data Loaded.")
    
    # 3. Init History File
    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'w') as f:
            json.dump([], f)

class ChatRequest(BaseModel):
    query: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    matched_issue: str
    confidence: float
    customer_action: str
    workshop_action: str
    response_text: str
    session_id: str

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    global vo, df, doc_embeddings
    
    try:
        user_query = request.query
        session_id = request.session_id
        
        # Create new session if none provided
        if not session_id:
            session_id = str(uuid.uuid4())
            
        # Embed query
        query_res = vo.embed([user_query], model="voyage-2", input_type="query")
        query_emb = np.array(query_res.embeddings)

        scores = cosine_similarity(query_emb, doc_embeddings)[0]
        best_idx = np.argmax(scores)
        best_score = float(scores[best_idx])
        
        row = df.iloc[best_idx]
        
        customer_action = str(row['Solution_Customer'])
        workshop_action = str(row['Solution_Workshop'])
        matched_issue = str(row['Problem'])
        
        # Clean data
        if str(customer_action).lower().strip() == 'nan':
            customer_action = "Contact Company Service"

        response_text = ""
        if best_score < 0.65:
            response_text = f"I'm not entirely sure (Confidence: {best_score:.2f}). Did you mean: {matched_issue}?"
        else:
            response_text = f"Found a match for: {matched_issue}"

        chat_response = ChatResponse(
            matched_issue=matched_issue,
            confidence=best_score,
            customer_action=customer_action,
            workshop_action=workshop_action,
            response_text=response_text,
            session_id=session_id
        )

        # Save to session history
        save_to_session(session_id, user_query, chat_response)

        return chat_response

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def save_to_session(session_id: str, query: str, response: ChatResponse):
    try:
        with open(HISTORY_FILE, 'r') as f:
            sessions = json.load(f)
        
        # Find existing session
        session = next((s for s in sessions if s['id'] == session_id), None)
        
        user_msg = {"role": "user", "content": query, "timestamp": datetime.now().isoformat()}
        bot_msg = {"role": "bot", "data": response.dict(), "timestamp": datetime.now().isoformat()}
        
        if session:
            session['messages'].append(user_msg)
            session['messages'].append(bot_msg)
            session['last_updated'] = datetime.now().isoformat()
            # Move to top
            sessions.remove(session)
            sessions.insert(0, session)
        else:
            # Create new session
            new_session = {
                "id": session_id,
                "title": query[:50] + ("..." if len(query) > 50 else ""), # Use first query as title
                "created_at": datetime.now().isoformat(),
                "last_updated": datetime.now().isoformat(),
                "messages": [user_msg, bot_msg]
            }
            sessions.insert(0, new_session)
        
        # Limit total sessions
        sessions = sessions[:50]
        
        with open(HISTORY_FILE, 'w') as f:
            json.dump(sessions, f, indent=2)
            
    except Exception as e:
        print(f"Error saving history: {e}")

@app.get("/history")
async def get_history_list():
    """Returns list of sessions (summaries only)"""
    try:
        if not os.path.exists(HISTORY_FILE):
            return []
        with open(HISTORY_FILE, 'r') as f:
            sessions = json.load(f)
            # Return only metadata, not full messages to save bandwidth
            summaries = [{
                "id": s["id"],
                "title": s["title"],
                "date": s["created_at"]
            } for s in sessions]
            return summaries
    except Exception as e:
        return []

@app.get("/history/{session_id}")
async def get_session_details(session_id: str):
    """Returns full messages for a specific session"""
    try:
        with open(HISTORY_FILE, 'r') as f:
            sessions = json.load(f)
            session = next((s for s in sessions if s['id'] == session_id), None)
            if session:
                return session
            raise HTTPException(status_code=404, detail="Session not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
