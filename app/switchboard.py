from __future__ import annotations

from dataclasses import dataclass, fields

from app.users import User, ForeignUser, LocalUser

import re

LOCAL_PHONE_PREFIX = "+7"

MIN_PHONE_NUMBER_LEN = 10
MAX_PHONE_NUMBER_LEN = 18

PHONE_NUMBER_REGEX = re.compile(
    rf"^\+\d{{{MIN_PHONE_NUMBER_LEN},{MAX_PHONE_NUMBER_LEN}}}$"
)

CALL_PARAMS_NUMBER = 6


@dataclass(slots=True)
class ActiveCall:
    caller: User
    receiver: User

    @property
    def is_cross_border(self) -> bool:
        return type(self.caller) is not type(self.receiver)


@dataclass(slots=True)
class RawUserData:
    id: str
    fullname: str
    phone: str

    def __post_init__(self) -> None:
        for field in fields(self):
            value = getattr(self, field.name)
            setattr(self, field.name, value.strip())

        try:
            int(self.id)
        except ValueError:
            raise ValueError(f"User id must be int: {self.id}")

        if not PHONE_NUMBER_REGEX.fullmatch(self.phone):
            raise ValueError(f"Wrong phone number format: {self.phone}")

        parts = self.fullname.strip().split()

        if len(parts) < 2:
            raise ValueError(f"Fullname should consist of at least two parts: {self.fullname}")

        if not all([part.isalpha() for part in parts]):
            raise ValueError(f"Fullname should consist of letters only: {self.fullname}")

    @property
    def int_id(self):
        return int(self.id)


class Switchboard:
    def __init__(self) -> None:
        self._active_calls: list[ActiveCall] = []
        self._active_calls_count = 0
        self._cross_border_calls_count = 0

    def register_call(self, raw_call: str) -> ActiveCall:
        """
        Метод должен принимать только 1 строку и возвращать класс ActiveCall.
        На входе строка должна быть вида "caller_id,caller_name,caller_phone,reciever_id,reciever_name,reciever_phone"

        Например: "1001,Иван Петров,+71234567890,1085,Адам Яковлев,+71255556666"
        """

        caller_data, receiver_data = self._parse_raw_call(raw_call)

        if caller_data.id == receiver_data.id:
            raise ValueError(
                f"Call members must have different id: {caller_data.id}, {receiver_data.id}"
            )

        caller = self._create_user(caller_data)
        receiver = self._create_user(receiver_data)

        call = ActiveCall(caller, receiver)

        self._active_calls.append(call)
        self._increment_counters(call)

        return call

    def get_active_calls_count(self) -> int:
        return self._active_calls_count

    def get_cross_border_calls_count(self) -> int:
        return self._cross_border_calls_count

    def _parse_raw_call(self, raw_call: str) -> tuple[RawUserData, RawUserData]:
        parts = raw_call.split(",")

        if len(parts) != CALL_PARAMS_NUMBER:
            raise ValueError(f"Wrong raw_call string format: {raw_call}")

        separation_index = CALL_PARAMS_NUMBER // 2

        caller_data = RawUserData(*parts[:separation_index])
        reciever_data = RawUserData(*parts[separation_index:])

        return caller_data, reciever_data

    def _create_user(self, data: RawUserData) -> User:
        UserType = (
            LocalUser if data.phone.startswith(LOCAL_PHONE_PREFIX) else ForeignUser
        )

        return UserType(id=data.int_id, fullname=data.fullname, phone=data.phone)

    def _increment_counters(self, call: ActiveCall) -> None:
        self._active_calls_count += 1

        if call.is_cross_border:
            self._cross_border_calls_count += 1
