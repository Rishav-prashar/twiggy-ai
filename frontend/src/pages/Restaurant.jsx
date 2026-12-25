import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { ArrowLeft, ShoppingCart } from "lucide-react";
import api from "../api/client";
import { useAuth } from "../context/AuthContext";

function Restaurant() {
    const { restaurantId } = useParams();

    const [dishes, setDishes] = useState([]);
    const [loading, setLoading] = useState(true);
    const [message, setMessage] = useState("");
    const [error, setError] = useState("");

    const { isAuthenticated } = useAuth();

    useEffect(() => {
        const fetchMenu = async () => {
            try {
                const response = await api.get(
                    `/restaurants/${restaurantId}/menu`
                );
                setDishes(response.data);
            } catch {
                setError("Could not load this restaurant's menu.");
            } finally {
                setLoading(false);
            }
        };

        fetchMenu();
    }, [restaurantId]);

    const addToCart = async (dishId) => {
        if (!isAuthenticated) {
            setMessage("Please login before adding items to your cart.");
            return;
        }

        try {
            await api.post("/cart/items", {
                dish_id: dishId,
                quantity: 1,
            });
            setMessage("Dish added to cart successfully!");
        } catch (err) {
            setMessage(
                err.response?.data?.detail || "Could not add dish to cart."
            );
        }
    };

    return (
        <div className="page-container">
            <header className="navbar">
                <Link to="/" className="brand">Twiggy AI</Link>
                <Link to="/cart"><ShoppingCart size={18} /> Cart</Link>
            </header>

            <main className="restaurant-section">
                <Link to="/" className="back-link">
                    <ArrowLeft size={18} /> Back to restaurants
                </Link>

                <h1>Restaurant Menu</h1>

                {message && <p>{message}</p>}
                {loading && <p>Loading menu...</p>}
                {error && <p className="error-message">{error}</p>}

                <div className="restaurant-grid">
                    {dishes.map((dish) => (
                        <article className="restaurant-card" key={dish.id}>
                            <div className="restaurant-image">🍽️</div>

                            <div className="restaurant-info">
                                <h3>{dish.name}</h3>
                                <p>{dish.veg_type} · {dish.spice_level}</p>
                                <p>₹{dish.price}</p>
                                <p>⭐ {dish.rating}</p>

                                <button onClick={() => addToCart(dish.id)}>
                                    Add to Cart
                                </button>
                            </div>
                        </article>
                    ))}
                </div>

                {!loading && dishes.length === 0 && !error && (
                    <p>No dishes available.</p>
                )}
            </main>
        </div>
    );
}

export default Restaurant;