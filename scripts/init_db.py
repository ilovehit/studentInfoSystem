import os
from app import create_app, db
from app.models import User


def main():
    app = create_app()
    with app.app_context():
        db.create_all()

        if not User.query.filter_by(username="admin").first():
            admin = User(username="admin", role="admin")
            admin.set_password("admin123")
            db.session.add(admin)

        if not User.query.filter_by(username="user").first():
            user = User(username="user", role="user")
            user.set_password("user123")
            db.session.add(user)

        db.session.commit()
        print("Database initialized and users seeded.")


if __name__ == "__main__":
    main()


