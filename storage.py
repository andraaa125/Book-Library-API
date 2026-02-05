from __future__ import annotations

from typing import Dict, List
from uuid import UUID

from fastapi import HTTPException

from models import Book, Member, Loan


BOOKS: Dict[str, Book] = {}          # key = isbn
MEMBERS: Dict[UUID, Member] = {}     # key = member_id
LOANS: Dict[UUID, Loan] = {}         # key = loan_id


def add_book(book: Book) -> Book:
    if book.isbn in BOOKS:
        raise HTTPException(status_code=409, detail="Book with this ISBN already exists")
    BOOKS[book.isbn] = book
    return book


def get_book(isbn: str) -> Book:
    book = BOOKS.get(isbn)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


def add_member(member: Member) -> Member:
    # email unic (opțional, dar util)
    for m in MEMBERS.values():
        if m.email.lower() == member.email.lower():
            raise HTTPException(status_code=409, detail="Email already registered")
    MEMBERS[member.member_id] = member
    return member


def get_member(member_id: UUID) -> Member:
    member = MEMBERS.get(member_id)
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    return member


def active_loans_for_member(member_id: UUID) -> List[Loan]:
    return [loan for loan in LOANS.values() if loan.member_id == member_id and loan.return_date is None]


def create_loan(loan: Loan) -> Loan:
    book = get_book(loan.isbn)
    member = get_member(loan.member_id)

    if book.available_copies <= 0:
        raise HTTPException(status_code=400, detail="No available copies for this book")

    if len(active_loans_for_member(member.member_id)) >= member.max_books:
        raise HTTPException(status_code=400, detail="Member has reached borrowing limit")

    # scădem o copie disponibilă
    book.available_copies -= 1
    BOOKS[book.isbn] = book

    LOANS[loan.loan_id] = loan
    return loan
