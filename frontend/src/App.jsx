
import { useState, useRef, useEffect } from "react";
import {
    Send, Bot, User, Loader2, Plus, MessageSquare,
    Settings, UserCircle, Wrench, CheckCircle2
} from "lucide-react";

function App() {
    const [messages, setMessages] = useState([]);
    const [input, setInput] = useState("");
    const [loading, setLoading] = useState(false);
    const [history, setHistory] = useState([]); // List of sessions
    const [sessionId, setSessionId] = useState(null);

    const messagesEndRef = useRef(null);

    // Initial Load
    useEffect(() => {
        fetchHistoryList();
        startNewChat();
    }, []);

    const fetchHistoryList = async () => {
        try {
            const res = await fetch("http://localhost:8000/history");
            const data = await res.json();
            setHistory(data);
        } catch (e) {
            console.error("Failed to load history list", e);
        }
    };

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    const startNewChat = () => {
        setSessionId(null); // Backend will generate new ID on first message
        setMessages([{
            id: "init",
            type: "bot",
            data: {
                response_text: "Hello! I'm your advanced vehicle support AI. Describe your issue, and I'll analyze the best solution for you.",
                matched_issue: null
            }
        }]);
    };

    const loadSession = async (sessId) => {
        setLoading(true);
        try {
            const res = await fetch(`http://localhost:8000/history/${sessId}`);
            const data = await res.json();

            // Convert backend messages format to frontend format
            const loadedMessages = data.messages.map((msg, index) => ({
                id: index,
                type: msg.role === 'user' ? 'user' : 'bot',
                text: msg.content || (msg.data ? null : "Error"), // User msg has content
                data: msg.data // Bot msg has data
            }));

            setSessionId(sessId);
            setMessages(loadedMessages);
        } catch (e) {
            console.error("Failed to load session", e);
        } finally {
            setLoading(false);
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!input.trim() || loading) return;

        const userText = input;
        setInput("");

        // Add User Message immediately
        const userMsg = { id: Date.now(), type: "user", text: userText };
        setMessages(prev => [...prev, userMsg]);
        setLoading(true);

        try {
            const response = await fetch("http://localhost:8000/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    query: userText,
                    session_id: sessionId // Send current ID if exists
                }),
            });

            const data = await response.json();

            // Update Session ID if this was a new chat
            if (!sessionId) {
                setSessionId(data.session_id);
                // Refresh history list to show the new chat in sidebar
                fetchHistoryList();
            }

            // Add Bot Message
            const botMsg = {
                id: Date.now() + 1,
                type: "bot",
                data: data
            };

            setMessages(prev => [...prev, botMsg]);

        } catch (error) {
            setMessages(prev => [...prev, {
                id: Date.now() + 1,
                type: "bot",
                data: {
                    response_text: "Sorry, I cannot connect to the vehicle database right now. Please check your connection.",
                    matched_issue: null
                }
            }]);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="app-container">
            {/* Sidebar */}
            <aside className="sidebar">
                <div className="sidebar-header">
                    <Bot className="text-blue-400" size={28} />
                    <span className="logo-text">AutoMinds AI</span>
                </div>

                <button className="new-chat-btn" onClick={startNewChat}>
                    <Plus size={18} /> New Diagnosis
                </button>

                <div className="history-section">
                    <div className="history-label">Past Diagnoses</div>
                    {history.map((item) => (
                        <div
                            key={item.id}
                            className={`history-item ${sessionId === item.id ? 'active' : ''}`}
                            onClick={() => loadSession(item.id)}
                        >
                            <MessageSquare size={14} />
                            <span>{item.title}</span>
                        </div>
                    ))}
                </div>

                <div className="sidebar-footer">
                    <div className="footer-item">
                        <Settings size={18} /> Settings
                    </div>
                    <div className="footer-item">
                        <UserCircle size={18} /> Driver Profile
                    </div>
                </div>
            </aside>

            {/* Main Chat */}
            <main className="main-content">
                <header className="chat-header">
                    <h2>Vehicle Diagnostic Assistant</h2>
                    {sessionId && <span style={{ fontSize: '0.8rem', color: '#94a3b8' }}>Session: {sessionId.slice(0, 8)}...</span>}
                </header>

                <div className="chat-messages">
                    {messages.map((msg) => (
                        <div key={msg.id} className={`message ${msg.type}`}>
                            <div className="avatar">
                                {msg.type === "user" ? <User size={20} color="white" /> : <Bot size={20} color="white" />}
                            </div>

                            <div className="message-content">
                                {msg.type === "user" ? (
                                    <div className="message-bubble">{msg.text}</div>
                                ) : (
                                    <div className="message-bubble">
                                        {!msg.data.matched_issue ? (
                                            <div>{msg.data.response_text}</div>
                                        ) : (
                                            <div className="bot-card">
                                                <div className="info-badge">
                                                    <CheckCircle2 size={12} />
                                                    {Math.round(msg.data.confidence * 100)}% Match
                                                </div>

                                                <div className="issue-title">{msg.data.matched_issue}</div>

                                                <div>
                                                    <div className="section-label">Recommended Action</div>
                                                    <div className="action-box">
                                                        {(!msg.data.customer_action || msg.data.customer_action.toLowerCase() === 'nan')
                                                            ? "Contact Company Service"
                                                            : msg.data.customer_action}
                                                    </div>
                                                </div>

                                                {/* Only show Workshop Action if it's not 'nan' and has content */}
                                                {msg.data.workshop_action &&
                                                    msg.data.workshop_action.toLowerCase() !== 'nan' && (
                                                        <div>
                                                            <div className="section-label" style={{ color: '#fbbf24' }}>
                                                                <Wrench size={12} style={{ display: 'inline', marginRight: 4 }} />
                                                                Workshop Attention
                                                            </div>
                                                            <div className="action-box workshop">
                                                                {msg.data.workshop_action}
                                                            </div>
                                                        </div>
                                                    )}
                                            </div>
                                        )}
                                    </div>
                                )}
                            </div>
                        </div>
                    ))}
                    {loading && (
                        <div className="message bot">
                            <div className="avatar"><Loader2 className="spin" size={20} color="white" /></div>
                            <div className="message-buffer" style={{ color: '#94a3b8', padding: '10px' }}>Analyzing vehicle data...</div>
                        </div>
                    )}
                    <div ref={messagesEndRef} />
                </div>

                <div className="input-area">
                    <form className="input-container" onSubmit={handleSubmit}>
                        <input
                            className="chat-input"
                            value={input}
                            onChange={(e) => setInput(e.target.value)}
                            placeholder="Describe the problem..."
                            disabled={loading}
                        />
                        <button type="submit" className="send-btn" disabled={loading || !input.trim()}>
                            <Send size={20} />
                        </button>
                    </form>
                </div>
            </main>

            <style>{`
        .spin { animation: spin 1s linear infinite; }
        @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
        .history-item.active { background-color: rgba(59, 130, 246, 0.2); color: white; border-left: 2px solid #3b82f6; }
      `}</style>
        </div>
    );
}

export default App;
