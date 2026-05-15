from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Board:
    id: str
    name: str
    url: str | None = None
    closed: bool = False


@dataclass(frozen=True, slots=True)
class TrelloList:
    id: str
    name: str
    id_board: str
    closed: bool = False


@dataclass(frozen=True, slots=True)
class Card:
    id: str
    name: str
    id_list: str
    desc: str = ""
    url: str | None = None
    closed: bool = False
    due: str | None = None
    due_complete: bool = False
