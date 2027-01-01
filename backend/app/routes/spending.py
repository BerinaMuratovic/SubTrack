"""Handles requests for the user's own spending."""

from fastapi import APIRouter, Depends, Request

from app.dependencies import CurrentUser, forbid_storing
from app.schemas import SpendingResponse
from app.services import spending
from app.services.spending import Spending

router = APIRouter(prefix="/spending", dependencies=[Depends(forbid_storing)])


@router.get("", response_model=SpendingResponse)
def read_spending(user: CurrentUser, request: Request) -> Spending:
    """Show what the active subscriptions cost per month and per year."""
    return spending.read_spending(request.app.state.engine, user.id)
