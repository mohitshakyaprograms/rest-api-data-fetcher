from src.parser import parse_posts, parse_users

RAW_USER = {
    "id": 1,
    "name": "Leanne Graham",
    "username": "Bret",
    "email": "sincere@april.biz",
    "address": {"city": "Gwenborough"},
    "company": {"name": "Romaguera-Crona"},
}


def test_parse_users_flattens_nested_fields():
    users = parse_users([RAW_USER])
    assert users == [
        {
            "id": 1,
            "name": "Leanne Graham",
            "username": "Bret",
            "email": "sincere@april.biz",
            "city": "Gwenborough",
            "company_name": "Romaguera-Crona",
        }
    ]


def test_parse_users_drops_incomplete_records():
    bad = {"id": 2, "name": "No Email"}
    assert parse_users([RAW_USER, bad]) == parse_users([RAW_USER])
    assert parse_users(None) == []


def test_parse_posts_filters_unknown_authors_and_incomplete():
    posts = [
        {"id": 1, "userId": 1, "title": "hello", "body": "line1\nline2"},
        {"id": 2, "userId": 99, "title": "orphan", "body": "x"},
        {"id": 3, "userId": 1, "body": "missing title"},
    ]
    result = parse_posts(posts, valid_user_ids={1})
    assert result == [{"id": 1, "user_id": 1, "title": "hello", "body": "line1 line2"}]
