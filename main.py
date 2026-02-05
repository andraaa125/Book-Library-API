from fastapi import FastAPI

from models import Book, MemberCreate, Member, LoanCreate, Loan
from storage import add_book, get_book, add_member, create_loan

app = FastAPI(title="Book Library API", version="1.0")


@app.post("/books", response_model=Book)
def post_book(book: Book) -> Book:
    return add_book(book)


@app.get("/books/{isbn}", response_model=Book)
def get_book_by_isbn(isbn: str) -> Book:
    return get_book(isbn)


@app.post("/members", response_model=Member)
def post_member(member_in: MemberCreate) -> Member:
    member = Member(
        name=member_in.name,
        email=member_in.email,
        age=member_in.age,
        membership_type=member_in.membership_type,
    )
    return add_member(member)


@app.post("/loans", response_model=Loan)
def post_loan(loan_in: LoanCreate) -> Loan:
    loan = Loan(
        isbn=loan_in.isbn,
        member_id=loan_in.member_id,
        loan_date=loan_in.loan_date,
        due_date=loan_in.due_date,
        return_date=loan_in.return_date,
    )
    return create_loan(loan)
