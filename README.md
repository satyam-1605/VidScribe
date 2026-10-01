# 🎬 VidScribe: AI Video & Meeting Intelligence

VidScribe turns long videos and meeting recordings into searchable knowledge. Give it a YouTube link or an audio/video file and it produces a transcript, an executive summary, action items, key decisions, and open questions. It then opens a chat interface where you can ask questions that are answered from the transcript using RAG (retrieval-augmented generation).

It supports **English** and **Hinglish** (mixed Hindi-English) speech.

---

## ✨ Features

- **Multi-source input:** YouTube URLs or local files (`.mp3`, `.wav`, `.m4a`, `.mp4`).
- **Two transcription engines:**
  - **English:** OpenAI Whisper, running locally on CPU.
  - **Hinglish:** Sarvam AI STT API, which converts code-mixed Hindi-English speech into English text. Chosen after testing both engines on code-mixed audio.
- **Structured insights:** meeting title, summary, action items (with owners and deadlines where mentioned), key decisions, and unresolved questions, generated with Mistral AI.
- **Chat with your video (RAG):** a local ChromaDB vector store keeps answers grounded in the transcript.
- **Two interfaces:** a Streamlit workspace (dark charcoal and gold theme) and a command-line interface.

---

## 🧠 How It Works

```
YouTube URL / local file
        │
        ▼
 Audio processing ── yt-dlp download, convert to 16 kHz mono WAV, split into 10-minute chunks
        │
        ▼
 Transcription ───── English → Whisper (local)
        │            Hinglish → Sarvam STT (API, 25-second pieces per request)
        ▼
   Transcript
     │          │
     ▼          ▼
 Summaries    Vector store ── 500-char chunks, 50 overlap, all-MiniLM-L6-v2 embeddings, ChromaDB
 + insights        │
 (Mistral)         ▼
              RAG chat ── top-4 retrieval → Mistral answers from retrieved context
```

### Design decisions

| Choice | Value | Why |
| --- | --- | --- |
| Audio format | 16 kHz mono WAV | Standard input for speech models |
| Audio chunk length | 10 minutes | Keeps long recordings manageable in memory |
| Sarvam request size | 25-second pieces | Stays within the API's per-request audio limit |
| Summarization chunks | 3,000 characters, 200 overlap | Fits long transcripts in the LLM context; overlap preserves boundary context |
| Retrieval chunks | 500 characters, 50 overlap | Small chunks for precise retrieval |
| Retrieval depth | top-4 | Balances context coverage and prompt size |
| Temperature | 0.2 (extraction), 0.3 (summary and chat) | Low values for consistent, grounded output |

---

## 🛠️ Tech Stack

| Area | Tools |
| --- | --- |
| Language | Python |
| UI | Streamlit with custom CSS |
| Transcription | `openai-whisper`, Sarvam AI STT |
| LLM | Mistral AI (`mistral-small-latest`) via `langchain-mistralai` |
| RAG | LangChain, ChromaDB |
| Embeddings | Hugging Face `all-MiniLM-L6-v2` (`sentence-transformers`) |
| Media | `yt-dlp`, `pydub`, FFmpeg |

---

## 📁 Project Structure

```
VidScribe/
├── app.py              # Streamlit workspace
├── main.py             # CLI entry point
├── core/               # Transcription, summarization, extraction, vector store, RAG
├── utils/              # Audio download, conversion, and chunking
├── requirements.txt
└── .env                # API keys (not committed)
```

---

## 🚀 Setup

### Prerequisites

- Python 3.10 or newer
- [FFmpeg](https://ffmpeg.org/download.html) installed and on your system `PATH`
- A [Mistral AI](https://console.mistral.ai/) API key
- A [Sarvam AI](https://www.sarvam.ai/) API key (only for Hinglish transcription)

### Installation

```bash
git clone https://github.com/satyam-1605/VidScribe.git
cd VidScribe

# With uv (recommended)
uv pip install -r requirements.txt

# Or with pip
pip install -r requirements.txt
```

### Configuration

Create a `.env` file in the project root:

```env
# Required for summaries, insights, and the RAG chatbot
MISTRAL_API_KEY=your_mistral_api_key_here

# Required only for Hinglish transcription
SARVAM_API_KEY=your_sarvam_api_key_here

# Optional: Whisper model size (tiny, base, small, medium, large). Default: small
WHISPER_MODEL=small

# Optional: Sarvam STT model. Default: saaras:v3
SARVAM_STT_MODEL=saaras:v3
```

---

## 💻 Usage

### Streamlit workspace (recommended)

```bash
uv run streamlit run app.py
# or: streamlit run app.py
```

Open <http://localhost:8501>, choose a language, add a YouTube link or upload a file, and start the analysis. When it finishes, review the summary and insights, then ask questions in the chat panel.

### Command line

```bash
python main.py
```

1. Enter a YouTube URL or a local file path.
2. Choose `english` or `hinglish`.
3. Read the summary in the console, then ask questions interactively.

---



## 🙌 Acknowledgements

[OpenAI Whisper](https://github.com/openai/whisper) · [Sarvam AI](https://www.sarvam.ai/) · [Mistral AI](https://mistral.ai/) · [LangChain](https://www.langchain.com/) · [ChromaDB](https://www.trychroma.com/) · [Streamlit](https://streamlit.io/)