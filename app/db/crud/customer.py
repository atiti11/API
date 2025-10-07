from typing import Optional, List
from uuid import UUID
from app.db.models import Customer
from datetime import datetime


async def create_customer(
    email: str,
    name: Optional[str] = None,
    phone: Optional[str] = None,
    time_to_contact: Optional[str] = None,
) -> Customer:
    """Create a new customer"""
    customer = Customer(
        email=email, name=name, phone=phone, time_to_contact=time_to_contact
    )
    await customer.save()
    return customer


async def get_customer_by_id(customer_id: UUID) -> Optional[Customer]:
    """Get customer by ID"""
    return await Customer.objects().where(Customer.id == customer_id).first()


async def get_customer_by_email(email: str) -> Optional[Customer]:
    """Get customer by email"""
    return await Customer.objects().where(Customer.email == email).first()


async def get_all_customers(skip: int = 0, limit: int = 100) -> List[Customer]:
    """Get all customers with pagination"""
    return await Customer.objects().offset(skip).limit(limit)


async def search_customers(
    query: str, skip: int = 0, limit: int = 100
) -> List[Customer]:
    """Search customers by name or email"""
    return (
        await Customer.objects()
        .where((Customer.name.like(f"%{query}%")) | (Customer.email.like(f"%{query}%")))
        .offset(skip)
        .limit(limit)
    )


async def update_customer(
    customer_id: UUID,
    name: Optional[str] = None,
    email: Optional[str] = None,
    phone: Optional[str] = None,
    time_to_contact: Optional[str] = None,
) -> Customer:
    """Update customer"""
    customer = await get_customer_by_id(customer_id)
    if not customer:
        raise ValueError("Customer not found")

    if name is not None:
        customer.name = name
    if email is not None:
        customer.email = email
    if phone is not None:
        customer.phone = phone
    if time_to_contact is not None:
        customer.time_to_contact = time_to_contact

    await customer.save()
    return customer


async def delete_customer(customer_id: UUID) -> bool:
    """Delete customer"""
    result = await Customer.delete().where(Customer.id == customer_id)
    return result > 0


async def count_customers() -> int:
    """Count total customers"""
    return await Customer.count()
