"""Parsing and filtering layer.

Turns raw JSONPlaceholder-style records into flat, validated rows that
match the database schema. Records missing required fields are dropped.
"""


def parse_users(raw_users):
    """Flatten nested user records; drop users missing id/name/email."""
    users = []
    for raw in raw_users or []:
        if not raw.get("id") or not raw.get("name") or not raw.get("email"):
            continue
        address = raw.get("address") or {}
        company = raw.get("company") or {}
        users.append(
            {
                "id": raw["id"],
                "name": raw["name"],
                "username": raw.get("username"),
                "email": raw["email"],
                "city": address.get("city"),
                "company_name": company.get("name"),
            }
        )
    return users


def parse_posts(raw_posts, valid_user_ids=None):
    """Validate post records; optionally keep only posts whose author exists."""
    posts = []
    for raw in raw_posts or []:
        if not raw.get("id") or not raw.get("userId") or not raw.get("title"):
            continue
        if valid_user_ids is not None and raw["userId"] not in valid_user_ids:
            continue
        posts.append(
            {
                "id": raw["id"],
                "user_id": raw["userId"],
                "title": raw["title"],
                "body": (raw.get("body") or "").replace("\n", " "),
            }
        )
    return posts
