
import api from "./client";

export const sendChatMessage = async (message, conversationId = null) => {
    const response = await api.post("/chat/", {
        message: message,
        conversation_id: conversationId,
    });

    return response.data;
};
