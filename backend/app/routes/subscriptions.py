"""Handles requests for the user's own subscriptions."""

from collections.abc import Iterator
from contextlib import contextmanager

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.dependencies import CurrentUser, RecordId, Today, forbid_storing
from app.schemas import SubscriptionChanges, SubscriptionInput, SubscriptionResponse
from app.services import subscriptions
from app.services.categories import CategoryNotFoundError
from app.services.subscriptions import SubscriptionData

NOT_FOUND = {status.HTTP_404_NOT_FOUND: {"description": "Subscription not found"}}

router = APIRouter(prefix="/subscriptions", dependencies=[Depends(forbid_storing)])


@contextmanager
def answer_expected_errors() -> Iterator[None]:
    """Turn the errors of the service into answers."""
    try:
        yield
    except subscriptions.SubscriptionNotFoundError:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, "This subscription does not exist."
        ) from None
    except CategoryNotFoundError:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, "This category does not exist."
        ) from None
    except subscriptions.RenewalDateMissingError:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            "An active subscription needs a renewal date.",
        ) from None


@router.get("", response_model=list[SubscriptionResponse])
def list_subscriptions(
    user: CurrentUser, today: Today, request: Request
) -> list[SubscriptionData]:
    """List all own subscriptions, starting with the next renewal."""
    return subscriptions.list_subscriptions(request.app.state.engine, user.id, today)


@router.post(
    "", status_code=status.HTTP_201_CREATED, response_model=SubscriptionResponse
)
def create_subscription(
    data: SubscriptionInput, user: CurrentUser, today: Today, request: Request
) -> SubscriptionData:
    """Create a subscription."""
    with answer_expected_errors():
        return subscriptions.create_subscription(
            request.app.state.engine, user.id, data.model_dump(), today
        )


@router.get(
    "/{subscription_id}", response_model=SubscriptionResponse, responses=NOT_FOUND
)
def read_subscription(
    subscription_id: RecordId, user: CurrentUser, today: Today, request: Request
) -> SubscriptionData:
    """Read one subscription."""
    with answer_expected_errors():
        return subscriptions.find_subscription(
            request.app.state.engine, user.id, subscription_id, today
        )


@router.patch(
    "/{subscription_id}", response_model=SubscriptionResponse, responses=NOT_FOUND
)
def change_subscription(
    subscription_id: RecordId,
    data: SubscriptionChanges,
    user: CurrentUser,
    today: Today,
    request: Request,
) -> SubscriptionData:
    """Change only the fields in the request."""
    changes = data.model_dump(exclude_unset=True)
    with answer_expected_errors():
        return subscriptions.change_subscription(
            request.app.state.engine, user.id, subscription_id, changes, today
        )


@router.delete(
    "/{subscription_id}", status_code=status.HTTP_204_NO_CONTENT, responses=NOT_FOUND
)
def delete_subscription(
    subscription_id: RecordId, user: CurrentUser, request: Request
) -> None:
    """Delete a subscription permanently."""
    with answer_expected_errors():
        subscriptions.delete_subscription(
            request.app.state.engine, user.id, subscription_id
        )
