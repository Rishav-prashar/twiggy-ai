
from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordBearer

from app.core.dependencies import get_current_user
from app.models.users import User
from app.schemas.chat import ChatRequest, ChatResponse
from app.agent.agent import run_agent

router = APIRouter(prefix="/chat", tags=["Chat"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    access_token: str = Depends(oauth2_scheme),
    current_user: User = Depends(get_current_user),
):
    reply = await run_agent(
        message=request.message,
        access_token=access_token,
    )

    return ChatResponse(reply=reply)
