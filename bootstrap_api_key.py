from uuid import uuid4

from sqlmodel import Session

from app.core.db import engine, create_db_and_tables
from app.models.account import Account, APIKey


def main() -> None:
    create_db_and_tables()

    with Session(engine) as session:
        # create an account
        account = Account(
            name="Test Account",
            email="test@example.com",
        )
        session.add(account)
        session.commit()
        session.refresh(account)

        # create an API key for it
        key_value = uuid4().hex
        api_key = APIKey(
            key=key_value,
            account_id=account.id,
        )
        session.add(api_key)
        session.commit()

        print("Created account:")
        print(f"  id={account.id}, email={account.email}")
        print("API key:")
        print(f"  {key_value}")


if __name__ == "__main__":
    main()
