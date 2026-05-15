from typing import Any, Protocol

from trello_mcp.domain.entities import Board, Card, TrelloList


class TrelloRepository(Protocol):
    async def list_boards(self) -> list[Board]:
        ...

    async def list_lists(self, board_id: str) -> list[TrelloList]:
        ...

    async def list_cards(self, list_id: str) -> list[Card]:
        ...

    async def create_card(
        self,
        list_id: str,
        name: str,
        desc: str | None = None,
    ) -> Card:
        ...

    async def move_card(
        self,
        card_id: str,
        target_list_id: str,
    ) -> Card:
        ...

    async def add_comment(
        self,
        card_id: str,
        comment: str,
    ) -> dict[str, Any]:
        ...

    async def update_card_name(
        self,
        card_id: str,
        name: str,
    ) -> Card:
        ...

    async def update_card_description(
        self,
        card_id: str,
        desc: str,
    ) -> Card:
        ...

    async def archive_card(
        self,
        card_id: str,
    ) -> Card:
        ...

    async def set_card_due_date(
        self,
        card_id: str,
        due: str,
    ) -> Card:
        ...

    async def search_cards(
        self,
        query: str,
        board_id: str | None = None,
        limit: int = 10,
    ) -> list[Card]:
        ...
