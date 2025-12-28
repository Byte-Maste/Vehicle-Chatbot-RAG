# Vehicle Support Chatbot

A RAG-based chatbot using VoyageAI embeddings and a React frontend.

## Prerequisites
- **Python 3.8+**
- **Node.js** (for the frontend)
- **VoyageAI API Key**

## Usage

### One-Click Start (Windows)
Double-click the `run_chatbot.bat` file.
It will:
1. Set up a Python virtual environment.
2. Install all dependencies.
3. Process your data and generate embeddings (if missing).
4. Launch the Backend API and Frontend Web App.

### Manual Installation (First Time Only)

**1. Backend Setup**
```powershell
# Create Virtual Environment
python -m venv venv

# Activate Virtual Environment (Windows)
.\venv\Scripts\activate

# Install Dependencies
pip install -r requirements.txt

# Prepare Data
python prepare_data.py
python generate_embeddings.py
```

**2. Frontend Setup**
```powershell
cd frontend
npm install
```

### How to Run Manually

**Step 1: Start Backend**
Open a terminal in the root folder:
```powershell
.\venv\Scripts\activate
python api.py
```
*Server will start at http://localhost:8000*

**Step 2: Start Frontend**
Open a **new** terminal in the `frontend` folder:
```powershell
cd frontend
npm run dev
```
*App will start at http://localhost:5173*

## Configuration
Ensure you have a `.env` file in the root directory:
```
VOYAGE_API_KEY=pa-your-voyage-key...
```
