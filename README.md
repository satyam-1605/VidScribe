# 🎬 VidScribe — AI Video & Meeting Intelligence

VidScribe is a premium AI-powered SaaS meeting assistant and video intelligence workspace. It processes YouTube video links or uploaded audio/video files, transcribes speech in multiple languages (English and Hinglish), extracts structured insights (summaries, action items, decisions, questions), and spawns an interactive RAG-powered chatbot workspace to query your meetings.

---

## ✨ Features

- **Multi-source Analysis**: Analyze direct YouTube URLs or upload local audio/video files (`.mp3`, `.wav`, `.m4a`, `.mp4`).
- **Flexible Transcription Engines**:
  - **English**: Powered locally on CPU using OpenAI's **Whisper** model.
  - **Hinglish**: Powered by **Sarvam AI STT API** to translate mixed Hindi-English speech into standard English text.
- **Deep Cognitive Insights**: Generates meeting titles, professional summaries, Owner/Deadline-mapped Action Items, Key Decisions, and Unresolved Questions via **Mistral AI** (`mistral-small-latest`).
- **Meeting Chat (RAG)**: Connects a local **ChromaDB** vector store to a Conversational QA pipeline to allow asking specific, context-bounded questions about the video.
- **Premium Workspace Design**: A custom Linear-inspired Dark Charcoal & Gold/Amber frontend UI built in Streamlit, optimized for readability and featuring smooth scrolling and high density.

---

## 🛠️ Technology Stack

- **Core**: Python
- **UI Platform**: Streamlit (with custom CSS overriding default layout/padding limits)
- **Transcription**: `openai-whisper`, `sarvam-api`
- **RAG & Orchestration**: `langchain`, `langchain-huggingface`, `langchain-chroma`
- **Embedding Model**: HuggingFace `all-MiniLM-L6-v2` via `sentence-transformers`
- **LLM Engine**: Mistral AI API (`mistral-small-latest`) via `langchain-mistralai`
- **Media Processing**: `yt-dlp`, `pydub` (utilizing FFmpeg)

---

## 🚀 Setup & Installation

### Prerequisites
Make sure you have **FFmpeg** installed on your system path.
This project is optimized to run with **`uv`**, the extremely fast Python package installer.

### 1. Clone & Navigate
```bash
git clone https://github.com/satyam-1605/VidScribe.git
cd VidScribe
```

### 2. Configure Environment Variables
Create a `.env` file in the root directory:
```env
# Required for Summaries, Key Items, and RAG Chatbot
MISTRAL_API_KEY=your_mistral_api_key_here

# Required ONLY if using Hinglish transcription
SARVAM_API_KEY=your_sarvam_key_here

# Optional: Default Whisper model size (tiny, base, small, medium, large)
WHISPER_MODEL=small
```

### 3. Install Dependencies
Initialize and sync your virtual environment:
```bash
# Sync packages via uv
uv pip install -r requirements.txt



---

## 💻 Running the Application

### Option A: Streamlit Workspace Interface (Recommended)
Launch the premium web workspace:
```bash
uv run streamlit run app.py
```
Open [http://localhost:8501](http://localhost:8501) in your browser.

### Option B: Command Line Interface (CLI)
Run the pipeline in your terminal:
```bash
python main.py
```
1. Enter a YouTube URL or a path to a local audio/video file.
2. Select language (`english` or `hinglish`).
3. View the console summary output and ask questions interactively inside the terminal prompt.
