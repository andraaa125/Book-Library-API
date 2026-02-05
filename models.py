from __future__ import annotations

import re
from datetime import date
from typing import Optional, Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator, model_validator


EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


class Book(BaseModel):
    isbn: str
    title: str
    author: str
    publication_year: int
    available_copies: int
    total_copies: int

    @field_validator("isbn")
    @classmethod
    def isbn_must_be_13_digits(cls, v: str) -> str:
        v = v.strip()
        if not (v.isdigit() and len(v) == 13):
            raise ValueError("isbn must be exactly 13 digits")
        return v

    @field_validator("title", "author")
    @classmethod
    def non_empty_string(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("must be a non-empty string")
        return v

    @field_validator("publication_year")
    @classmethod
    def valid_publication_year(cls, v: int) -> int:
        current_year = date.today().year
        if v < 1000 or v > current_year:
            raise ValueError(f"publication_year must be between 1000 and {current_year}")
        return v

    @field_validator("available_copies")
    @classmethod
    def available_non_negative(cls, v: int) -> int:
        if v < 0:
            raise ValueError("available_copies must be non-negative")
        return v

    @field_validator("total_copies")
    @classmethod
    def total_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("total_copies must be positive")
        return v

    @model_validator(mode="after")
    def available_must_not_exceed_total(self) -> "Book":
        if self.available_copies > self.total_copies:
            raise ValueError("available_copies must be <= total_copies")
        return self


class MemberCreate(BaseModel):
    # input pentru POST /members (nu primește member_id/max_books, le setăm noi)
    name: str
    email: str
    age: int
    membership_type: Literal["student", "faculty", "public"]

    @field_validator("name")
    @classmethod
    def name_min_2_chars(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 2:
            raise ValueError("name must be at least 2 characters")
        return v

    @field_validator("email")
    @classmethod
    def valid_email(cls, v: str) -> str:
        v = v.strip()
        if not EMAIL_REGEX.match(v):
            raise ValueError("email must be a valid email format")
        return v

    @field_validator("age")
    @classmethod
    def age_range(cls, v: int) -> int:
        if v < 5 or v > 120:
            raise ValueError("age must be between 5 and 120")
        return v


class Member(BaseModel):
    member_id: UUID = Field(default_factory=uuid4)
    name: str
    email: str
    age: int
    membership_type: Literal["student", "faculty", "public"]
    max_books: int = 0

    @field_validator("name")
    @classmethod
    def name_min_2_chars(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 2:
            raise ValueError("name must be at least 2 characters")
        return v

    @field_validator("email")
    @classmethod
    def valid_email(cls, v: str) -> str:
        v = v.strip()
        if not EMAIL_REGEX.match(v):
            raise ValueError("email must be a valid email format")
        return v

    @field_validator("age")
    @classmethod
    def age_range(cls, v: int) -> int:
        if v < 5 or v > 120:
            raise ValueError("age must be between 5 and 120")
        return v

    @model_validator(mode="after")
    def set_max_books_from_type(self) -> "Member":
        if self.membership_type == "student":
            self.max_books = 5
        elif self.membership_type == "faculty":
            self.max_books = 10
        else:
            self.max_books = 3
        return self


class LoanCreate(BaseModel):
    # input pentru POST /loans (loan_id auto, loan_date default)
    isbn: str
    member_id: UUID
    loan_date: date = Field(default_factory=date.today)
    due_date: date
    return_date: Optional[date] = None

    @field_validator("isbn")
    @classmethod
    def isbn_must_be_13_digits(cls, v: str) -> str:
        v = v.strip()
        if not (v.isdigit() and len(v) == 13):
            raise ValueError("isbn must be exactly 13 digits")
        return v

    @model_validator(mode="after")
    def validate_dates(self) -> "LoanCreate":
        if self.due_date <= self.loan_date:
            raise ValueError("due_date must be after loan_date")
        if self.return_date is not None and self.return_date <= self.loan_date:
            raise ValueError("return_date must be after loan_date")
        return self


class Loan(BaseModel):
    loan_id: UUID = Field(default_factory=uuid4)
    isbn: str
    member_id: UUID
    loan_date: date = Field(default_factory=date.today)
    due_date: date
    return_date: Optional[date] = None

    @field_validator("isbn")
    @classmethod
    def isbn_must_be_13_digits(cls, v: str) -> str:
        v = v.strip()
        if not (v.isdigit() and len(v) == 13):
            raise ValueError("isbn must be exactly 13 digits")
        return v

    @model_validator(mode="after")
    def validate_dates(self) -> "Loan":
        if self.due_date <= self.loan_date:
            raise ValueError("due_date must be after loan_date")
        if self.return_date is not None and self.return_date <= self.loan_date:
            raise ValueError("return_date must be after loan_date")
        return self
