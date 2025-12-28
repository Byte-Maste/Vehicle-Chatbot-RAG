
import pandas as pd
import numpy as np
import os
import pickle
import voyageai
from sklearn.metrics.pairwise import cosine_similarity
from dotenv import load_dotenv

load_dotenv()

# Load Check
if not os.path.exists('embeddings.pkl'):
    print("Error: 'embeddings.pkl' not found. Please run 'generate_embeddings.py' first.")
    exit(1)

print("Loading embeddings...")
with open('embeddings.pkl', 'rb') as f:
    data = pickle.load(f)
    df = data['df']
    doc_embeddings = data['embeddings']

voyage_api_key = os.getenv("VOYAGE_API_KEY")
if not voyage_api_key:
    # Fallback to verify if it was saved under OPENAI named slot by mistake (unlikely but safe)
    print("Error: VOYAGE_API_KEY not found in .env.")
    exit(1)

vo = voyageai.Client(api_key=voyage_api_key)

def get_chatbot_response(user_query):
    try:
        # Embed query
        # input_type="query" is optimized for retrieval queries
        query_res = vo.embed([user_query], model="voyage-2", input_type="query")
        query_emb = np.array(query_res.embeddings)

        # Compute cosine similarity
        scores = cosine_similarity(query_emb, doc_embeddings)[0]
        
        # Get best match
        best_idx = np.argmax(scores)
        best_score = scores[best_idx]
        
        # Threshold: < 0.7 is often weak, but depends on domain. 
        # Using 0.65 as a safer cutoff for "I don't know".
        if best_score < 0.65:
            return f"I'm not sure (Confidence: {best_score:.2f}). Could you rephrase?"

        row = df.iloc[best_idx]
        
        # Return structured response
        response = (
            f"**Matched Issue**: {row['Problem']}\n"
            f"**Confidence**: {best_score:.2f}\n"
            f"--------------------------------------------------\n"
            f"**Action for Customer**: {row['Solution_Customer']}\n"
            f"**Workshop Action**: {row['Solution_Workshop']}"
        )
        return response

    except Exception as e:
        return f"An error occurred during search: {e}"

if __name__ == "__main__":
    print("Chatbot (VoyageAI Embeddings) initialized. Type 'exit' to quit.")
    while True:
        user_input = input("\nYou: ")
        if user_input.lower() in ['exit', 'quit']:
            break
        
        response = get_chatbot_response(user_input)
        print(f"\nBot:\n{response}")
