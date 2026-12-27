
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
    Search,
    ShoppingCart,
    Utensils,
    Bot,
    LogIn,
    UserPlus,
    LogOut,
} from "lucide-react";

import api from "../api/client";
import { useAuth } from "../context/AuthContext";

function Home() {
    const [restaurants, setRestaurants] = useState([]);
    const [search, setSearch] = useState("");
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    const { isAuthenticated, logout } = useAuth();

    useEffect(() => {
        const fetchRestaurants = async () => {
            try {
                const response = await api.get("/restaurants");
                setRestaurants(response.data);
            } catch {
                setError("Could not load restaurants. Check the backend.");
            } finally {
                setLoading(false);
            }
        };

        fetchRestaurants();
    }, []);

    const filteredRestaurants = restaurants.filter((restaurant) =>
        `${restaurant.name} ${restaurant.city} ${restaurant.cuisine}`
            .toLowerCase()
            .includes(search.toLowerCase())
    );

    return (
        <div className="home-page">
            <header className="navbar">
                <Link to="/" className="brand">
                    Twiggy AI
                </Link>

                <nav>
                    <Link to="/">Home</Link>

                    {isAuthenticated ? (
                        <>
                            <Link to="/cart">
                                <ShoppingCart size={18} /> Cart
                            </Link>

                            <Link to="/chat">
                                <Bot size={18} /> Chat with AI
                            </Link>

                            <button onClick={logout}>
                                <LogOut size={18} /> Logout
                            </button>
                        </>
                    ) : (
                        <>
                            <Link to="/login">
                                <LogIn size={18} /> Login
                            </Link>

                            <Link to="/register">
                                <UserPlus size={18} /> Register
                            </Link>
                        </>
                    )}
                </nav>
            </header>

            <section className="hero">
                <div>
                    <span className="hero-tag">
                        <Bot size={16} /> AI-powered food ordering
                    </span>

                    <h1>
                        What are you
                        <br />
                        craving today?
                    </h1>

                    <p>
                        Discover restaurants and delicious food with Twiggy AI.
                    </p>

                    {isAuthenticated ? (
                        <Link to="/chat" className="chat-ai-button">
                            <Bot size={20} />
                            Chat with Twiggy AI
                        </Link>
                    ) : (
                        <div className="hero-auth-buttons">
                            <Link to="/login" className="chat-ai-button">
                                <LogIn size={19} />
                                Login
                            </Link>

                            <Link to="/register" className="chat-ai-button">
                                <UserPlus size={19} />
                                Create Account
                            </Link>
                        </div>
                    )}

                    <div className="search-box">
                        <Search size={20} />

                        <input
                            value={search}
                            onChange={(e) => setSearch(e.target.value)}
                            placeholder="Search restaurants, cities or cuisines..."
                        />
                    </div>
                </div>

                <Utensils className="hero-icon" size={110} />
            </section>

            <main className="restaurant-section">
                <h2>Explore Restaurants</h2>
                <p>Find your next favourite meal.</p>

                {loading && <p>Loading restaurants...</p>}
                {error && <p className="error-message">{error}</p>}

                <div className="restaurant-grid">
                    {filteredRestaurants.map((restaurant) => (
                        <article
                            className="restaurant-card"
                            key={restaurant.id}
                        >
                            <div className="restaurant-image">
                                <Utensils size={38} />
                            </div>

                            <div className="restaurant-info">
                                <h3>{restaurant.name}</h3>

                                <p>
                                    {restaurant.cuisine} · {restaurant.city}
                                </p>

                                <p>⭐ {restaurant.rating}</p>

                                <Link to={`/restaurants/${restaurant.id}`}>
                                    View Menu →
                                </Link>
                            </div>
                        </article>
                    ))}
                </div>

                {!loading && filteredRestaurants.length === 0 && (
                    <p>No restaurants found.</p>
                )}
            </main>
        </div>
    );
}

export default Home;
