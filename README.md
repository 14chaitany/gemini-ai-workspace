# 🚀 Gemini Intelligent Workspace

A full-stack, session-based AI web application integrating Google's cutting-edge Gemini 2.5 Flash model. This workspace is designed to act as a stateful, intelligent assistant capable of real-time internet search grounding and persistent conversational memory.

## 🌟 Key Features

* **Real-Time Data Grounding:** Integrated with Google Search API to fetch live internet data (e.g., live stock prices, current news, weather) directly into the AI's context window.
* **Persistent Session Memory:** Engineered a custom SQLite database backend to automatically log and retrieve chat histories, transforming stateless API calls into a continuous, stateful user experience.
* **Threaded Conversations:** Implemented unique session tracking, allowing users to maintain, view, and switch between multiple independent conversation threads seamlessly.
* **Dynamic Frontend Rendering:** Built a responsive, dual-pane UI using HTML/CSS and vanilla JavaScript. Features include a Dark/Light theme toggle and real-time Markdown parsing.

## 🛠️ Technical Architecture

* **Backend Environment:** Python, Flask 
* **Database Engine:** SQLite (Built-in Relational DB)
* **AI Integration:** Google GenAI SDK (`google-genai`)
* **Frontend:** HTML5, CSS3, JavaScript

## ⚙️ Local Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/14chaitany/gemini-ai-workspace.git](https://github.com/14chaitany/gemini-ai-workspace.git)
   cd gemini-ai-workspace
Install the required dependencies:

Bash
pip install -r requirements.txt
Configure your API Key:
Open assistant.py and replace YOUR_GEMINI_API_KEY_HERE with your active Google AI Studio key.

Initialize the application:

Bash
python assistant.py
Access the workspace:
Open your web browser and navigate to http://127.0.0.1:5000