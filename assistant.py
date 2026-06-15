from flask import Flask, request, jsonify, render_template_string
from google import genai
from google.genai import types
import sqlite3

# 1. Initialize the Gemini Client
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY_HERE"
client = genai.Client(api_key=GEMINI_API_KEY)

search_tool = types.Tool(google_search=types.GoogleSearch())
config = types.GenerateContentConfig(tools=[search_tool])
chat_session = client.chats.create(model='gemini-2.5-flash', config=config)

# 2. Database Setup Function
def setup_database():
    conn = sqlite3.connect('chat_history.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  sender TEXT,
                  message TEXT)''')
    conn.commit()
    conn.close()

setup_database()

# 3. Initialize Flask App
app = Flask(__name__)

# 4. Web Page with Sidebar Layout
HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Gemini Intelligent Workspace</title>
    <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
    <style>
        :root { 
            --bg-color: #f3f4f6; 
            --card-bg: #ffffff; 
            --text-primary: #1f2937; 
            --text-secondary: #4b5563; 
            --border-color: #e5e7eb; 
            --user-bubble: #2563eb; 
            --user-text: #ffffff; 
            --bot-bubble: #f3f4f6; 
            --bot-text: #1f2937; 
            --accent-gradient: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%); 
            --sidebar-bg: #e5e7eb;
        }
        [data-theme="dark"] { 
            --bg-color: #0f172a; 
            --card-bg: #1e293b; 
            --text-primary: #f8fafc; 
            --text-secondary: #94a3b8; 
            --border-color: #334155; 
            --user-bubble: #3b82f6; 
            --user-text: #ffffff; 
            --bot-bubble: #334155; 
            --bot-text: #f8fafc; 
            --accent-gradient: linear-gradient(135deg, #60a5fa 0%, #3b82f6 100%); 
            --sidebar-bg: #111827;
        }

        * { box-sizing: border-box; margin: 0; padding: 0; transition: background-color 0.2s ease, color 0.2s ease; }
        body { font-family: system-ui, -apple-system, sans-serif; background-color: var(--bg-color); color: var(--text-primary); display: flex; justify-content: center; align-items: center; min-height: 100vh; padding: 20px; }
        
        /* Layout wrapper split into Sidebar and Main Chat Box */
        .app-layout {
            display: flex;
            width: 100%;
            max-width: 1100px;
            height: 85vh;
            background: var(--card-bg);
            border-radius: 16px;
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1);
            border: 1px solid var(--border-color);
            overflow: hidden;
        }

        /* Sidebar container on the left */
        .sidebar {
            width: 280px;
            background-color: var(--sidebar-bg);
            border-right: 1px solid var(--border-color);
            display: flex;
            flex-direction: column;
            padding: 16px;
        }
        .sidebar-title { font-size: 0.9rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-secondary); margin-bottom: 12px; }
        .history-list { flex-grow: 1; overflow-y: auto; display: flex; flex-direction: column; gap: 8px; }
        
        /* Individual past chat history item bubbles */
        .history-item {
            padding: 10px 12px;
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            font-size: 0.85rem;
            cursor: pointer;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            color: var(--text-primary);
        }
        .history-item:hover { background: var(--user-bubble); color: white; }

        /* Main workspace container on the right */
        .main-chat {
            flex-grow: 1;
            display: flex;
            flex-direction: column;
            background: var(--card-bg);
        }

        .header { padding: 20px; background: var(--accent-gradient); color: white; display: flex; justify-content: space-between; align-items: center; }
        .header h2 { font-size: 1.25rem; font-weight: 700; }
        .theme-btn { background: rgba(255, 255, 255, 0.2); border: none; color: white; padding: 8px 12px; border-radius: 20px; cursor: pointer; font-size: 0.85rem; }
        
        #chatbox { flex-grow: 1; padding: 24px; overflow-y: auto; display: flex; flex-direction: column; gap: 16px; }
        .msg-wrapper { display: flex; width: 100%; }
        .msg-wrapper.user { justify-content: flex-end; }
        .msg-wrapper.bot { justify-content: flex-start; }
        .msg { max-width: 80%; padding: 14px 20px; border-radius: 18px; font-size: 0.95rem; line-height: 1.6; animation: slideUp 0.3s ease-out forwards; }
        .msg p { margin-bottom: 8px; } .msg p:last-child { margin-bottom: 0; }
        .msg ul, .msg ol { margin-left: 20px; margin-bottom: 8px; }
        @keyframes slideUp { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
        
        .user .msg { background-color: var(--user-bubble); color: var(--user-text); border-bottom-right-radius: 4px; }
        .bot .msg { background-color: var(--bot-bubble); color: var(--bot-text); border-bottom-left-radius: 4px; }
        
        .interaction-panel { padding: 16px 20px; border-top: 1px solid var(--border-color); background: var(--card-bg); }
        .suggestions { display: flex; gap: 8px; margin-bottom: 12px; overflow-x: auto; padding-bottom: 4px; }
        .suggestion-pill { background: var(--bot-bubble); color: var(--text-secondary); border: 1px solid var(--border-color); padding: 6px 14px; border-radius: 20px; font-size: 0.85rem; cursor: pointer; white-space: nowrap; }
        .suggestion-pill:hover { background: var(--user-bubble); color: var(--user-text); }
        .input-area { display: flex; gap: 12px; }
        input[type="text"] { flex-grow: 1; padding: 14px 18px; border-radius: 24px; border: 1px solid var(--border-color); background: var(--bg-color); color: var(--text-primary); font-size: 0.95rem; outline: none; }
        button.send-btn { padding: 0 24px; background: var(--accent-gradient); color: white; border: none; border-radius: 24px; cursor: pointer; font-size: 0.95rem; font-weight: 600; }
        .new-chat-btn { background: var(--user-bubble); color: white; border: none; padding: 10px; border-radius: 8px; margin-bottom: 16px; cursor: pointer; font-weight: 600; font-size: 0.9rem; }
    </style>
</head>
<body>
    <div class="app-layout">
        <div class="sidebar">
            <button class="new-chat-btn" onclick="startNewChat()">+ New Chat Window</button>
            <div class="sidebar-title">Saved Conversations</div>
            <div id="historyList" class="history-list"></div>
        </div>

        <div class="main-chat">
            <div class="header">
                <h2>✨ Gemini Engine Assistant</h2>
                <button class="theme-btn" onclick="toggleTheme()">🌓 Theme</button>
            </div>
            
            <div id="chatbox">
                <div class="msg-wrapper bot"><div class="msg">Hello! I am initialized with Google Search Grounding. This is a clean window. Ask me anything!</div></div>
            </div>

            <div class="interaction-panel">
                <div class="suggestions">
                    <div class="suggestion-pill" onclick="useSuggestion(`What is the current Bitcoin price?`)">🪙 Bitcoin Price</div>
                    <div class="suggestion-pill" onclick="useSuggestion(`What is the current gold price per gram in INR?`)">🏆 Gold Price (India)</div>
                    <div class="suggestion-pill" onclick="useSuggestion(`Give me a brief overview of today's top news summaries`)">📰 Today's News</div>
                </div>
                <div class="input-area">
                    <input type="text" id="userInput" placeholder="Type a secure message..." onkeypress="handleKeyPress(event)">
                    <button class="send-btn" onclick="sendMessage()">Send</button>
                </div>
            </div>
        </div>
    </div>

    <script>
        // Global storage for the data we fetch
        let fullHistoryData = [];

        // When page opens, clear main box but load items into the sidebar
        window.onload = function() {
            loadSidebarHistory();
        };

        function loadSidebarHistory() {
            fetch('/get_history')
            .then(response => response.json())
            .then(data => {
                fullHistoryData = data;
                var historyList = document.getElementById("historyList");
                historyList.innerHTML = "";
                
                // Fill the sidebar only with the questions you asked
                data.forEach((msg, index) => {
                    if (msg.sender === "You") {
                        historyList.innerHTML += `<div class="history-item" onclick="loadSelectedChat(${index})">💬 ${msg.message}</div>`;
                    }
                });
            });
        }

        // If you click an item in the sidebar, it pulls that conversation exchange into your main window
        function loadSelectedChat(index) {
            var chatbox = document.getElementById("chatbox");
            chatbox.innerHTML = ""; // Clear active window
            
            // Render the clicked question
            let userMsg = fullHistoryData[index];
            chatbox.innerHTML += '<div class="msg-wrapper user"><div class="msg">' + userMsg.message + '</div></div>';
            
            // If there is an AI answer right after it, render it too
            if (index + 1 < fullHistoryData.length && fullHistoryData[index+1].sender === "Gemini") {
                let botMsg = fullHistoryData[index+1];
                let formattedReply = marked.parse(botMsg.message);
                chatbox.innerHTML += '<div class="msg-wrapper bot"><div class="msg">' + formattedReply + '</div></div>';
            }
            chatbox.scrollTop = chatbox.scrollHeight;
        }

        function startNewChat() {
            var chatbox = document.getElementById("chatbox");
            chatbox.innerHTML = '<div class="msg-wrapper bot"><div class="msg">Hello! Started a fresh window. Ask away!</div></div>';
        }

        function toggleTheme() {
            const currentTheme = document.documentElement.getAttribute('data-theme');
            if (currentTheme === 'dark') { document.documentElement.removeAttribute('data-theme'); } 
            else { document.documentElement.setAttribute('data-theme', 'dark'); }
        }
        function useSuggestion(text) { document.getElementById("userInput").value = text; sendMessage(); }
        
        function sendMessage() {
            var input = document.getElementById("userInput");
            var text = input.value;
            if(text.trim() === "") return;
            var chatbox = document.getElementById("chatbox");
            chatbox.innerHTML += '<div class="msg-wrapper user"><div class="msg">' + text + '</div></div>';
            input.value = "";
            chatbox.scrollTop = chatbox.scrollHeight;

            fetch('/chat', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({message: text})
            })
            .then(response => response.json())
            .then(data => {
                let formattedReply = marked.parse(data.reply);
                chatbox.innerHTML += '<div class="msg-wrapper bot"><div class="msg">' + formattedReply + '</div></div>';
                chatbox.scrollTop = chatbox.scrollHeight;
                loadSidebarHistory(); // Refresh the sidebar logs with the new question!
            });
        }
        function handleKeyPress(e) { if (e.key === 'Enter') sendMessage(); }
    </script>
</body>
</html>
"""

# 5. Define Web Routes
@app.route('/')
def home():
    return render_template_string(HTML_PAGE)

@app.route('/get_history', methods=['GET'])
def get_history():
    conn = sqlite3.connect('chat_history.db')
    cursor = conn.cursor()
    cursor.execute("SELECT sender, message FROM messages ORDER BY id ASC")
    rows = cursor.fetchall()
    conn.close()
    
    history = [{'sender': row[0], 'message': row[1]} for row in rows]
    return jsonify(history)

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message')
    
    conn = sqlite3.connect('chat_history.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO messages (sender, message) VALUES (?, ?)", ("You", user_message))
    conn.commit()

    try:
        response = chat_session.send_message(user_message)
        bot_reply = response.text
        
        cursor.execute("INSERT INTO messages (sender, message) VALUES (?, ?)", ("Gemini", bot_reply))
        conn.commit()
        conn.close() 
        
        return jsonify({'reply': bot_reply})
    except Exception as e:
        conn.close()
        return jsonify({'reply': f"Error: {str(e)}"})

if __name__ == '__main__':
    app.run(debug=True)