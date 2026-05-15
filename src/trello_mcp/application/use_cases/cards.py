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


class UpdateCardNameUseCase:
    def __init__(self, repository: TrelloRepository):
        self.repository = repository

    async def execute(self, card_id: str, name: str) -> Card:
        if not card_id.strip():
            raise ValueError("Card ID is required")
        if not name.strip():
            raise ValueError("Card name is required")

        return await self.repository.update_card_name(card_id=card_id, name=name)


class UpdateCardDescriptionUseCase:
    def __init__(self, repository: TrelloRepository):
        self.repository = repository

    async def execute(self, card_id: str, desc: str) -> Card:
        if not card_id.strip():
            raise ValueError("Card ID is required")

        return await self.repository.update_card_description(
            card_id=card_id,
            desc=desc,
        )


class ArchiveCardUseCase:
    def __init__(self, repository: TrelloRepository):
        self.repository = repository

    async def execute(self, card_id: str) -> Card:
        if not card_id.strip():
            raise ValueError("Card ID is required")

        return await self.repository.archive_card(card_id=card_id)


class SetCardDueDateUseCase:
    def __init__(self, repository: TrelloRepository):
        self.repository = repository

    async def execute(self, card_id: str, due: str) -> Card:
        if not card_id.strip():
            raise ValueError("Card ID is required")
        if not due.strip():
            raise ValueError("Due date is required")

        return await self.repository.set_card_due_date(card_id=card_id, due=due)


class SearchCardsUseCase:
    def __init__(self, repository: TrelloRepository):
        self.repository = repository

    async def execute(
        self,
        query: str,
        board_id: str | None = None,
        limit: int = 10,
        include_closed: bool = False,
    ) -> list[Card]:
        if not query.strip():
            raise ValueError("Search query is required")
        if board_id is not None and not board_id.strip():
            raise ValueError("Board ID cannot be blank")
        if limit < 1 or limit > 100:
            raise ValueError("Limit must be between 1 and 100")

        cards = await self.repository.search_cards(
            query=query,
            board_id=board_id,
            limit=limit,
        )
        if include_closed:
            return cards
        return [card for card in cards if not card.closed]
