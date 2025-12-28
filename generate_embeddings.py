
import pandas as pd
import voyageai
import os
import pickle
import numpy as np
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("VOYAGE_API_KEY")
if not api_key:
    print("Error: VOYAGE_API_KEY not found in .env")
    exit(1)

vo = voyageai.Client(api_key=api_key)

# Load data
try:
    df = pd.read_csv('Cleaned_Chatbot_Data.csv')
except FileNotFoundError:
    print("Error: Cleaned_Chatbot_Data.csv not found.")
    exit(1)

print(f"Loaded {len(df)} rows. Generating embeddings...")

# Combine Problem and Keywords for better context matching
# Handling NaN just in case
df['combined_text'] = df['Problem'].fillna('') + " " + df['Keywords_Basic'].fillna('')

documents = df['combined_text'].tolist()

# Generate embeddings
# Using voyage-2 (general purpose) or voyage-lite-02-instruct (fast/cheap)
# User said "embedding model", voyage-2 is a good default.
try:
    # VoyageAI python client: vo.embed(texts, model=...)
    result = vo.embed(documents, model="voyage-2", input_type="document")
    embeddings_np = np.array(result.embeddings)
    
    print(f"Generated embeddings shape: {embeddings_np.shape}")

    # Save to a pickle file containing both the DF and the matrix
    output_path = 'embeddings.pkl'
    with open(output_path, 'wb') as f:
        pickle.dump({'df': df, 'embeddings': embeddings_np}, f)

    print(f"Successfully saved data and embeddings to {output_path}")

except Exception as e:
    print(f"Error generating embeddings: {e}")
