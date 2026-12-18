import pytest
from pydantic import ValidationError

from app.api.schemas.user_schemas import PreferencesUpdate, UserOut


def test_preferences_accept_true_and_false():
    assert PreferencesUpdate(email_notifications=False).email_notifications \
        is False
    assert PreferencesUpdate(email_notifications=True).email_notifications


def test_preferences_require_the_field():
    with pytest.raises(ValidationError):
        PreferencesUpdate()


def test_user_out_defaults_to_email_notifications():
    user = UserOut(id=1, email="ion@usv.ro", name="Ion", role="LEAD",
                   affiliation_date="2021-10-01", team_id=1)
    assert user.email_notifications is True
