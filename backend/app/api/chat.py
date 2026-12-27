
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.users import User
from app.models.conversation import Conversation
from app.models.chat_message import ChatMessage
from app.schemas.chat import ChatRequest, ChatResponse
from app.agent.agent import run_agent

router = APIRouter(prefix="/chat", tags=["Chat"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    access_token: str = Depends(oauth2_scheme),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # 1. Create a new conversation or retrieve an existing one
    if request.conversation_id is None:
        conversation = Conversation(user_id=current_user.id)
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

    else:
        conversation = (
            db.query(Conversation)
            .filter(
                Conversation.id == request.conversation_id,
                Conversation.user_id == current_user.id,
            )
            .first()
        )

        if conversation is None:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found",
            )

    # 2. Retrieve the latest 20 messages from this conversation
    previous_messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.conversation_id == conversation.id)
        .order_by(ChatMessage.created_at.desc(), ChatMessage.id.desc())
        .limit(20)
        .all()
    )

    # Reverse so the LLM receives messages in chronological order
    previous_messages.reverse()

    conversation_history = [
        {
            "role": msg.role,
            "content": msg.content,
        }
        for msg in previous_messages
    ]

    # 3. Generate Twiggy's response using conversation history
    try:
        reply = await run_agent(
            message=request.message,
            access_token=access_token,
            conversation_history=conversation_history,
        )
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to process your message. Please try again.",
        )

    # 4. Save the user's message and Twiggy's reply
    user_message = ChatMessage(
        conversation_id=conversation.id,
        role="user",
        content=request.message,
    )

    assistant_message = ChatMessage(
        conversation_id=conversation.id,
        role="assistant",
        content=reply,
    )

    db.add_all([user_message, assistant_message])
    db.commit()

    # 5. Return the reply and conversation ID to the frontend
    return ChatResponse(
        reply=reply,
        conversation_id=conversation.id,
    )
