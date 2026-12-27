
import { useState } from "react";
import { Bot, Send, User } from "lucide-react";
import { sendChatMessage } from "../api/chat";
import { previewOrder, placeOrder } from "../api/orders";

function Chatbot() {
    const [message, setMessage] = useState("");
    const [loading, setLoading] = useState(false);
    const [previewing, setPreviewing] = useState(false);
    const [placing, setPlacing] = useState(false);

    // Restore conversation ID after page refresh
    const [conversationId, setConversationId] = useState(
        () => localStorage.getItem("twiggy_conversation_id")
    );

    const [orderPreview, setOrderPreview] = useState(null);
    const [highValueConfirmed, setHighValueConfirmed] = useState(false);

    const [messages, setMessages] = useState([
        {
            role: "assistant",
            content: "Hi! I'm Twiggy AI. What would you like to eat today?",
        },
    ]);

    const addAssistantMessage = (content) => {
        setMessages((previous) => [
            ...previous,
            { role: "assistant", content },
        ]);
    };

    const handleSend = async (e) => {
        e.preventDefault();

        if (!message.trim() || loading || placing) return;

        const userMessage = message.trim();

        setMessages((previous) => [
            ...previous,
            { role: "user", content: userMessage },
        ]);

        setMessage("");
        setLoading(true);

        try {
            // Send message with existing conversation ID
            const data = await sendChatMessage(
                userMessage,
                conversationId
            );

            // Save conversation ID returned by backend
            if (data.conversation_id) {
                setConversationId(data.conversation_id);

                localStorage.setItem(
                    "twiggy_conversation_id",
                    data.conversation_id
                );
            }

            addAssistantMessage(data.reply);

            // Invalidate old order preview after cart changes
            if (
                /add|remove|change|update|clear|empty|cart/i.test(userMessage)
            ) {
                setOrderPreview(null);
                setHighValueConfirmed(false);
            }

        } catch (error) {

            // Clear invalid conversation ID
            if (error.response?.status === 404) {
                setConversationId(null);
                localStorage.removeItem("twiggy_conversation_id");
            }

            addAssistantMessage(
                error.response?.data?.detail ||
                "Something went wrong. Please try again."
            );

        } finally {
            setLoading(false);
        }
    };

    const handlePreviewOrder = async () => {
        if (previewing || placing || loading) return;

        setPreviewing(true);
        setOrderPreview(null);
        setHighValueConfirmed(false);

        try {
            const data = await previewOrder();

            setOrderPreview(data);

            addAssistantMessage(
                "Your order preview is ready. Please review the details below."
            );

        } catch (error) {

            addAssistantMessage(
                error.response?.data?.detail ||
                "Unable to generate your order preview."
            );

        } finally {
            setPreviewing(false);
        }
    };

    const handlePlaceOrder = async () => {
        if (!orderPreview || placing) return;

        if (
            orderPreview.requires_extra_confirmation &&
            !highValueConfirmed
        ) {
            return;
        }

        setPlacing(true);

        try {
            const order = await placeOrder(
                orderPreview.confirmation_id,
                highValueConfirmed
            );

            addAssistantMessage(
                `Your order has been placed successfully! Order ID: ${order.id}. Total: ₹${Number(order.total_amount).toFixed(2)}.`
            );

            setOrderPreview(null);
            setHighValueConfirmed(false);

        } catch (error) {

            addAssistantMessage(
                error.response?.data?.detail ||
                "Unable to place your order. Please try again."
            );

        } finally {
            setPlacing(false);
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

                    {orderPreview && (
                        <div className="order-preview">

                            <h3>Order Preview</h3>

                            <p>
                                Please review your order before confirming.
                            </p>

                            <div className="order-items">

                                {orderPreview.items.map((item) => (
                                    <div
                                        key={item.dish_id}
                                        className="order-item"
                                    >
                                        <div>
                                            <strong>{item.dish_name}</strong>

                                            <p>
                                                {item.quantity} × ₹
                                                {Number(item.unit_price).toFixed(2)}
                                            </p>
                                        </div>

                                        <strong>
                                            ₹{Number(item.subtotal).toFixed(2)}
                                        </strong>
                                    </div>
                                ))}

                            </div>

                            <hr />

                            <div className="order-total">
                                <strong>Total Amount</strong>

                                <strong>
                                    ₹
                                    {Number(
                                        orderPreview.total_amount
                                    ).toFixed(2)}
                                </strong>
                            </div>

                            <p>
                                Confirmation expires:{" "}
                                {new Date(
                                    orderPreview.expires_at
                                ).toLocaleString()}
                            </p>

                            {orderPreview.requires_extra_confirmation && (
                                <label className="high-value-confirmation">

                                    <input
                                        type="checkbox"
                                        checked={highValueConfirmed}
                                        onChange={(e) =>
                                            setHighValueConfirmed(
                                                e.target.checked
                                            )
                                        }
                                        disabled={placing}
                                    />

                                    I explicitly approve this order above ₹2,000.

                                </label>
                            )}

                            <button
                                type="button"
                                onClick={handlePlaceOrder}
                                disabled={
                                    placing ||
                                    (orderPreview.requires_extra_confirmation &&
                                        !highValueConfirmed)
                                }
                            >
                                {placing
                                    ? "Placing Order..."
                                    : "Confirm & Place Order"}
                            </button>

                            <button
                                type="button"
                                onClick={() => {
                                    setOrderPreview(null);
                                    setHighValueConfirmed(false);
                                }}
                                disabled={placing}
                            >
                                Cancel Preview
                            </button>

                        </div>
                    )}

                    {previewing && (
                        <p className="chat-message assistant">
                            Preparing your order preview...
                        </p>
                    )}

                </div>

                <button
                    type="button"
                    onClick={handlePreviewOrder}
                    disabled={previewing || placing || loading}
                >
                    {previewing
                        ? "Preparing Preview..."
                        : "Preview Order"}
                </button>

                <form className="chat-input" onSubmit={handleSend}>

                    <input
                        value={message}
                        onChange={(e) => setMessage(e.target.value)}
                        placeholder="Ask Twiggy about food..."
                        disabled={loading || placing}
                    />

                    <button
                        type="submit"
                        disabled={loading || placing}
                    >
                        <Send size={20} />
                    </button>

                </form>

            </main>
        </div>
    );
}

export default Chatbot;
