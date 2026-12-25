import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ShoppingBag, ArrowLeft } from "lucide-react";
import api from "../api/client";

function Cart() {
    const [cart, setCart] = useState(null);
    const [preview, setPreview] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    const fetchCart = async () => {
        try {
            const response = await api.get("/cart/");
            setCart(response.data);
        } catch (err) {
            setError(err.response?.data?.detail || "Could not load cart.");
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchCart();
    }, []);

    const removeItem = async (dishId) => {
        try {
            await api.delete(`/cart/items/${dishId}`);
            setPreview(null);
            await fetchCart();
        } catch (err) {
            setError(err.response?.data?.detail || "Could not remove item.");
        }
    };

    const previewOrder = async () => {
        try {
            setError("");
            const response = await api.post("/orders/preview");
            setPreview(response.data);
        } catch (err) {
            setError(err.response?.data?.detail || "Could not preview order.");
        }
    };

    return (
        <div className="page-container">
            <header className="navbar">
                <Link to="/" className="brand">Twiggy AI</Link>
                <Link to="/">Home</Link>
            </header>

            <main className="restaurant-section">
                <Link to="/" className="back-link">
                    <ArrowLeft size={18} /> Continue shopping
                </Link>

                <h1><ShoppingBag size={25} /> Your Cart</h1>

                {loading && <p>Loading cart...</p>}
                {error && <p className="error-message">{error}</p>}

                {cart && (
                    <>
                        {cart.items.length === 0 ? (
                            <p>Your cart is empty.</p>
                        ) : (
                            <>
                                <div className="restaurant-grid">
                                    {cart.items.map((item) => (
                                        <article className="restaurant-card" key={item.id}>
                                            <div className="restaurant-info">
                                                <h3>Dish ID: {item.dish_id}</h3>
                                                <p>Quantity: {item.quantity}</p>
                                                <button onClick={() => removeItem(item.dish_id)}>
                                                    Remove
                                                </button>
                                            </div>
                                        </article>
                                    ))}
                                </div>

                                <button onClick={previewOrder}>
                                    Preview Order
                                </button>
                            </>
                        )}
                    </>
                )}

                {preview && (
                    <section className="order-preview">
                        <h2>Order Preview</h2>

                        {preview.items.map((item) => (
                            <p key={item.dish_id}>
                                {item.dish_name} × {item.quantity} — ₹{item.subtotal}
                            </p>
                        ))}

                        <h3>Total: ₹{preview.total_amount}</h3>

                        <p>
                            {preview.requires_extra_confirmation
                                ? "Extra confirmation is required."
                                : "No extra confirmation required."}
                        </p>

                        <p>Preview expires: {new Date(preview.expires_at).toLocaleString()}</p>
                        <p>Order placement will be added after we finish the frontend.</p>
                    </section>
                )}
            </main>
        </div>
    );
}

export default Cart;