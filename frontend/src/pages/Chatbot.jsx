
import { useState } from "react";
import { Bot, Send, User } from "lucide-react";
import { sendChatMessage } from "../api/chat";

function Chatbot() {
    const [message, setMessage] = useState("");
    const [loading, setLoading] = useState(false);
    const [messages, setMessages] = useState([
        {
            role: "assistant",
            content: "Hi! I'm Twiggy AI. What would you like to eat today?",
        },
    ]);

    const handleSend = async (e) => {
        e.preventDefault();

        if (!message.trim() || loading) return;

        const userMessage = message.trim();

        setMessages((previous) => [
            ...previous,
            { role: "user", content: userMessage },
        ]);

        setMessage("");
        setLoading(true);

        try {
            const data = await sendChatMessage(userMessage);

            setMessages((previous) => [
                ...previous,
                { role: "assistant", content: data.reply },
            ]);
        } catch (error) {
            setMessages((previous) => [
                ...previous,
                {
                    role: "assistant",
                    content:
                        error.response?.data?.detail ||
                        "Something went wrong. Please try again.",
                },
            ]);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="chat-page">
            <header className="navbar">
                <span className="brand">Twiggy AI</span>
                <a href="/">Home</a>
            </header>

            <main className="chat-container">
                <div className="chat-heading">
                    <Bot size={32} />
                    <div>
                        <h1>Chat with Twiggy</h1>
                        <p>Your AI food ordering assistant</p>
                    </div>
                </div>

                <div className="chat-messages">
                    {messages.map((item, index) => (
                        <div
                            className={`chat-message ${item.role}`}
                            key={index}
                        >
                            {item.role === "assistant" ? (
                                <Bot size={20} />
                            ) : (
                                <User size={20} />
                            )}
                            <p>{item.content}</p>
                        </div>
                    ))}

                    {loading && (
                        <p className="chat-message assistant">
                            Twiggy is thinking...
                        </p>
                    )}
                </div>

                <form className="chat-input" onSubmit={handleSend}>
                    <input
                        value={message}
                        onChange={(e) => setMessage(e.target.value)}
                        placeholder="Ask Twiggy about food..."
                        disabled={loading}
                    />
                    <button type="submit" disabled={loading}>
                        <Send size={20} />
                    </button>
                </form>
            </main>
        </div>
    );
}

export default Chatbot;
