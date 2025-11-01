from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID, uuid4
import datetime

from app.api.deps import get_current_user
from app.models.expense import Expense, ExpenseCreate
from app.models.trip import Trip
from app.core.supabase_client import fetch_objects, upsert_object, delete_object
from app.models.user import User

router = APIRouter()

@router.get('/trips/{trip_id}/expenses', response_model=list[Expense])
def get_expenses_for_trip(trip_id: UUID, user: User = Depends(get_current_user)):
    """
    Retrieve all expenses for a specific trip.
    """
    # Verify the user has access to this trip
    trip = fetch_objects(Trip, {'id': trip_id, 'user_id': user.id})
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    expenses = fetch_objects(Expense, {'trip_id': trip_id})
    return expenses

@router.post('/expenses', response_model=Expense, status_code=201)
def add_expense(expense: ExpenseCreate, user: User = Depends(get_current_user)):
    """
    Add a new expense to a trip.
    """
    # Verify the user has access to the trip the expense is being added to
    trip = fetch_objects(Trip, {'id': expense.trip_id, 'user_id': user.id})
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found or user does not have access")

    new_expense = Expense(
        id=uuid4(),
        created_at=datetime.datetime.now(datetime.timezone.utc),
        **expense.model_dump()
    )
    created_expense = upsert_object(new_expense)
    return created_expense

@router.put('/expenses/{expense_id}', response_model=Expense)
def update_expense(expense_id: UUID, expense_update: ExpenseCreate, user: User = Depends(get_current_user)):
    """
    Update an existing expense.
    """
    # Fetch the existing expense
    existing_expense_list = fetch_objects(Expense, {'id': expense_id})
    if not existing_expense_list:
        raise HTTPException(status_code=404, detail="Expense not found")
    existing_expense = existing_expense_list[0]

    # Verify the user has access to the trip this expense belongs to
    trip = fetch_objects(Trip, {'id': existing_expense.trip_id, 'user_id': user.id})
    if not trip:
        raise HTTPException(status_code=403, detail="User does not have access to this trip's expenses")

    # Update the expense data
    updated_expense_data = existing_expense.model_copy(update=expense_update.model_dump(exclude_unset=True))
    
    updated_expense = upsert_object(updated_expense_data)
    return updated_expense

@router.delete('/expenses/{expense_id}', status_code=204)
def delete_expense(expense_id: UUID, user: User = Depends(get_current_user)):
    """
    Delete an expense.
    """
    # Fetch the existing expense
    existing_expense_list = fetch_objects(Expense, {'id': expense_id})
    if not existing_expense_list:
        # This allows deletion to be idempotent
        return
    existing_expense = existing_expense_list[0]

    # Verify the user has access to the trip this expense belongs to
    trip = fetch_objects(Trip, {'id': existing_expense.trip_id, 'user_id': user.id})
    if not trip:
        raise HTTPException(status_code=403, detail="User does not have access to this trip's expenses")
    
    delete_object(Expense, expense_id)
    return
