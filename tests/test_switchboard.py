import pytest

from app.switchboard import Switchboard
from app.users import ForeignUser, LocalUser


def test_register_call_creates_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )

    assert isinstance(active_call.caller, LocalUser)
    assert isinstance(active_call.receiver, ForeignUser)
    assert active_call.caller.id == 1
    assert active_call.receiver.id == 2


def test_register_call_counts_active_calls() -> None:
    switchboard = Switchboard()

    switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,Petr Petrov,+78880000000"
    )
    switchboard.register_call(
        "3,John Smith,+15551234567,4,Jane Doe,+33123456789"
    )

    assert switchboard.get_active_calls_count() == 2


def test_register_call_counts_calls_between_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )
    switchboard.register_call(
        "3,Petr Petrov,+78880000000,4,Maria Petrova,+79991112233"
    )
    switchboard.register_call(
        "5,Jane Doe,+33123456789,6,Alex Doe,+442012345678"
    )

    assert switchboard.get_active_calls_count() == 3
    assert switchboard.get_cross_border_calls_count() == 1


@pytest.mark.parametrize("phone", ["+7123", "+20202020202020202020", "-1234567890"])
def test_register_call_raises_if_incorrect_phone(phone: str) -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError) as incorrect_phone:
        switchboard.register_call(f"1,Ivan Ivanov,{phone},2,John Smith,+15551234567")

    assert "Wrong phone number format" in str(incorrect_phone.value)


def test_register_call_raises_if_user_ids_are_the_same() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError) as same_users:
        switchboard.register_call("5,Jane Doe,+33123456789,5,Jane Doe,+33123456789")

    assert "Call members must have different id" in str(same_users.value)


@pytest.mark.parametrize(
    "call_string",
    [
        "5,Jane Doe,+33123456789",
        "5,Jane Doe,+33123456789,5,Jane Doe,+33123456789,5,Jane Doe,+33123456789",
    ],
)
def test_register_call_raises_if_raw_call_string_is_incorrect(call_string: str) -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError) as incorrect_args:
        switchboard.register_call(call_string)

    assert "Wrong raw_call string format" in str(incorrect_args.value)


def test_register_call_raises_if_user_id_is_not_a_number() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError) as incorrect_id:
        switchboard.register_call(
            "#1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
        )
    
    assert "User id must be int" in str(incorrect_id.value)


def test_call_counters_are_initialized_with_zeros() -> None:
    switchboard = Switchboard()

    assert switchboard.get_active_calls_count() == 0
    assert switchboard.get_cross_border_calls_count() == 0

@pytest.mark.parametrize(
    "fullname",
    [
        "John"
        "J0hn Sm1th",
    ],
)
def test_register_call_raises_if_user_fullname_is_incorrect(fullname: str) -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError) as incorrect_fullname:
        switchboard.register_call(
            f"5,Jane Doe,+33123456789,2,{fullname},+15551234567"
        )
    
    assert "Fullname should consist of" in str(incorrect_fullname.value)