"""Creeaza contul primului administrator (NEED-88).

Se ruleaza o singura data, dupa ce baza a fost creata cu db/RRM_productie.sql
si serverul a fost pornit macar o data (ca sa se aplice migrarile):

    python db/creeaza_admin.py
"""
import sys
from datetime import date
from getpass import getpass
from pathlib import Path

from sqlalchemy import select

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.db.database import SessionLocal  # noqa: E402
from app.models import User  # noqa: E402
from app.core.security import hash_password  # noqa: E402

MIN_PASSWORD_LENGTH = 6


def ask(prompt: str) -> str:
    value = input(prompt).strip()
    if not value:
        sys.exit("Campul nu poate fi gol.")
    return value


def main():
    email = ask("Email administrator: ").lower()
    if "@" not in email:
        sys.exit("Email invalid.")
    name = ask("Nume: ")
    password = getpass("Parola: ")
    if len(password) < MIN_PASSWORD_LENGTH:
        sys.exit(f"Parola trebuie sa aiba cel putin {MIN_PASSWORD_LENGTH} "
                 "caractere.")
    if getpass("Repeta parola: ") != password:
        sys.exit("Parolele nu coincid.")

    with SessionLocal() as db:
        if db.scalar(select(User).where(User.email == email)) is not None:
            sys.exit("Exista deja un cont cu acest email.")
        db.add(User(email=email, name=name, role="ADMIN",
                    password=hash_password(password),
                    affiliation_date=date.today(), team_id=None))
        db.commit()
    print(f"Administratorul {email} a fost creat.")


if __name__ == "__main__":
    main()
