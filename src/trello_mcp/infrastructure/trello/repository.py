from typing import Any

from trello_mcp.domain.entities import Board, Card, TrelloList
from trello_mcp.infrastructure.trello.client import TrelloClient


class TrelloApiRepository:
    def __init__(self, client: TrelloClient):
        self.client = client

    async def list_boards(self) -> list[Board]:
        data = await self.client.get(
            "/members/me/boards",
            params={
                "fields": "id,name,url,closed",
            },
        )
        return [
            Board(
                id=item["id"],
                name=item["name"],
                url=item.get("url"),
                closed=item.get("closed", False),
            )
            for item in data
        ]

    async def list_lists(self, board_id: str) -> list[TrelloList]:
        data = await self.client.get(
            f"/boards/{board_id}/lists",
            params={
                "fields": "id,name,closed,idBoard",
            },
        )
        return [
            TrelloList(
                id=item["id"],
                name=item["name"],
                id_board=item["idBoard"],
                closed=item.get("closed", False),
            )
            for item in data
        ]

    async def list_cards(self, list_id: str) -> list[Card]:
        data = await self.client.get(
            f"/lists/{list_id}/cards",
            params={
                "fields": "id,name,desc,url,idList,closed,due,dueComplete",
            },
        )
        return [self._to_card(item) for item in data]

    async def create_card(
        self,
        list_id: str,
        name: str,
        desc: str | None = None,
    ) -> Card:
        data = await self.client.post(
            "/cards",
            params={
                "idList": list_id,
                "name": name,
                "desc": desc,
            },
        )
        return self._to_card(data)

    async def move_card(
        self,
        card_id: str,
        target_list_id: str,
    ) -> Card:
        data = await self.client.put(
            f"/cards/{card_id}",
            params={
                "idList": target_list_id,
            },
        )
        return self._to_card(data)

    async def add_comment(
        self,
        card_id: str,
        comment: str,
    ) -> dict[str, Any]:
        return await self.client.post(
            f"/cards/{card_id}/actions/comments",
            params={
                "text": comment,
            },
        )

    async def update_card_name(
        self,
        card_id: str,
        name: str,
    ) -> Card:
        data = await self.client.put(
            f"/cards/{card_id}",
            params={
                "name": name,
            },
        )
        return self._to_card(data)

    async def update_card_description(
        self,
        card_id: str,
        desc: str,
    ) -> Card:
        data = await self.client.put(
            f"/cards/{card_id}",
            params={
                "desc": desc,
            },
        )
        return self._to_card(data)

    async def archive_card(
        self,
        card_id: str,
    ) -> Card:
        data = await self.client.put(
            f"/cards/{card_id}",
            params={
                "closed": "true",
            },
        )
        return self._to_card(data)

    async def set_card_due_date(
        self,
        card_id: str,
        due: str,
    ) -> Card:
        data = await self.client.put(
            f"/cards/{card_id}",
            params={
                "due": due,
            },
        )
        return self._to_card(data)

    async def search_cards(
        self,
        query: str,
        board_id: str | None = None,
        limit: int = 10,
    ) -> list[Card]:
        params: dict[str, Any] = {
            "query": query,
            "modelTypes": "cards",
            "card_fields": "id,name,desc,url,idList,closed,due,dueComplete",
            "cards_limit": str(limit),
        }
        if board_id:
            params["idBoards"] = board_id

        data = await self.client.get("/search", params=params)
        return [self._to_card(item) for item in data.get("cards", [])]

    def _to_card(self, item: dict[str, Any]) -> Card:
        return Card(
            id=item["id"],
            name=item["name"],
            desc=item.get("desc", ""),
            url=item.get("url"),
            id_list=item["idList"],
            closed=item.get("closed", False),
            due=item.get("due"),
            due_complete=item.get("dueComplete", False),
        )
