
import api from "./client";

export const previewOrder = async () => {
    const response = await api.post("/orders/preview");
    return response.data;
};

export const placeOrder = async (
    confirmationId,
    highValueConfirmed = false
) => {
    const response = await api.post("/orders/place", {
        confirmation_id: confirmationId,
        user_confirmed: true,
        high_value_confirmed: highValueConfirmed,
    });

    return response.data;
};
