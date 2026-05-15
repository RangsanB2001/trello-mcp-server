from trello_mcp.domain.entities import Card
from trello_mcp.domain.repositories import TrelloRepository


class ListCardsUseCase:
    def __init__(self, repository: TrelloRepository):
        self.repository = repository

    async def execute(
        self,
        list_id: str,
        include_closed: bool = False,
    ) -> list[Card]:
        cards = await self.repository.list_cards(list_id)
        if include_closed:
            return cards
        return [card for card in cards if not card.closed]


class CreateCardUseCase:
    def __init__(self, repository: TrelloRepository):
        self.repository = repository

    async def execute(
        self,
        list_id: str,
        name: str,
        desc: str | None = None,
    ) -> Card:
        if not list_id.strip():
            raise ValueError("List ID is required")
        if not name.strip():
            raise ValueError("Card name is required")

        return await self.repository.create_card(
            list_id=list_id,
            name=name,
            desc=desc,
        )


class MoveCardUseCase:
    def __init__(self, repository: TrelloRepository):
        self.repository = repository

    async def execute(
        self,
        card_id: str,
        target_list_id: str,
    ) -> Card:
        if not card_id.strip():
            raise ValueError("Card ID is required")
        if not target_list_id.strip():
            raise ValueError("Target list ID is required")

        return await self.repository.move_card(
            card_id=card_id,
            target_list_id=target_list_id,
        )


class AddCommentUseCase:
    def __init__(self, repository: TrelloRepository):
        self.repository = repository

    async def execute(
        self,
        card_id: str,
        comment: str,
    ) -> dict:
        if not card_id.strip():
            raise ValueError("Card ID is required")
        if not comment.strip():
            raise ValueError("Comment is required")

        return await self.repository.add_comment(
            card_id=card_id,
            comment=comment,
        )
