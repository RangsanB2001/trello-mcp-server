import asyncio

import pytest

from trello_mcp.application.use_cases.boards import ListBoardsUseCase
from trello_mcp.application.use_cases.cards import (
    AddCommentUseCase,
    ArchiveCardUseCase,
    CreateCardUseCase,
    ListCardsUseCase,
    MoveCardUseCase,
    SearchCardsUseCase,
    SetCardDueDateUseCase,
    UpdateCardDescriptionUseCase,
    UpdateCardNameUseCase,
)
from trello_mcp.application.use_cases.lists import ListListsUseCase
from trello_mcp.domain.entities import Board, Card, TrelloList


class FakeTrelloRepository:
    def __init__(self):
        self.created_card = None
        self.moved_card = None
        self.comment = None
        self.updated_name = None
        self.updated_desc = None
        self.archived_card = None
        self.due_date = None
        self.search = None

    async def list_boards(self):
        return [
            Board(id="board-1", name="Active", closed=False),
            Board(id="board-2", name="Closed", closed=True),
        ]

    async def list_lists(self, board_id: str):
        return [
            TrelloList(id="list-1", name="Todo", id_board=board_id, closed=False),
            TrelloList(id="list-2", name="Done", id_board=board_id, closed=True),
        ]

    async def list_cards(self, list_id: str):
        return [
            Card(id="card-1", name="Open", id_list=list_id, closed=False),
            Card(id="card-2", name="Archived", id_list=list_id, closed=True),
        ]

    async def create_card(self, list_id: str, name: str, desc: str | None = None):
        self.created_card = {"list_id": list_id, "name": name, "desc": desc}
        return Card(id="card-new", name=name, id_list=list_id, desc=desc or "")

    async def move_card(self, card_id: str, target_list_id: str):
        self.moved_card = {"card_id": card_id, "target_list_id": target_list_id}
        return Card(id=card_id, name="Moved", id_list=target_list_id)

    async def add_comment(self, card_id: str, comment: str):
        self.comment = {"card_id": card_id, "comment": comment}
        return {"id": "comment-1", "data": self.comment}

    async def update_card_name(self, card_id: str, name: str):
        self.updated_name = {"card_id": card_id, "name": name}
        return Card(id=card_id, name=name, id_list="list-1")

    async def update_card_description(self, card_id: str, desc: str):
        self.updated_desc = {"card_id": card_id, "desc": desc}
        return Card(id=card_id, name="Updated", id_list="list-1", desc=desc)

    async def archive_card(self, card_id: str):
        self.archived_card = card_id
        return Card(id=card_id, name="Archived", id_list="list-1", closed=True)

    async def set_card_due_date(self, card_id: str, due: str):
        self.due_date = {"card_id": card_id, "due": due}
        return Card(id=card_id, name="Due", id_list="list-1", due=due)

    async def search_cards(
        self,
        query: str,
        board_id: str | None = None,
        limit: int = 10,
    ):
        self.search = {"query": query, "board_id": board_id, "limit": limit}
        return [
            Card(id="card-1", name="Match", id_list="list-1", closed=False),
            Card(id="card-2", name="Closed match", id_list="list-1", closed=True),
        ]


def test_list_boards_filters_closed_by_default():
    result = asyncio.run(ListBoardsUseCase(FakeTrelloRepository()).execute())

    assert [board.id for board in result] == ["board-1"]


def test_list_boards_can_include_closed():
    result = asyncio.run(
        ListBoardsUseCase(FakeTrelloRepository()).execute(include_closed=True)
    )

    assert [board.id for board in result] == ["board-1", "board-2"]


def test_list_lists_filters_closed_by_default():
    result = asyncio.run(
        ListListsUseCase(FakeTrelloRepository()).execute(board_id="board-1")
    )

    assert [item.id for item in result] == ["list-1"]


def test_list_cards_filters_closed_by_default():
    result = asyncio.run(
        ListCardsUseCase(FakeTrelloRepository()).execute(list_id="list-1")
    )

    assert [card.id for card in result] == ["card-1"]


def test_create_card_validates_name():
    with pytest.raises(ValueError, match="Card name is required"):
        asyncio.run(
            CreateCardUseCase(FakeTrelloRepository()).execute(
                list_id="list-1",
                name=" ",
            )
        )


def test_create_card_delegates_to_repository():
    repository = FakeTrelloRepository()

    card = asyncio.run(
        CreateCardUseCase(repository).execute(
            list_id="list-1",
            name="Ship it",
            desc="Release checklist",
        )
    )

    assert card.id == "card-new"
    assert repository.created_card == {
        "list_id": "list-1",
        "name": "Ship it",
        "desc": "Release checklist",
    }


def test_move_card_validates_inputs():
    with pytest.raises(ValueError, match="Target list ID is required"):
        asyncio.run(
            MoveCardUseCase(FakeTrelloRepository()).execute(
                card_id="card-1",
                target_list_id=" ",
            )
        )


def test_add_comment_validates_comment():
    with pytest.raises(ValueError, match="Comment is required"):
        asyncio.run(
            AddCommentUseCase(FakeTrelloRepository()).execute(
                card_id="card-1",
                comment=" ",
            )
        )


def test_update_card_name_validates_name():
    with pytest.raises(ValueError, match="Card name is required"):
        asyncio.run(
            UpdateCardNameUseCase(FakeTrelloRepository()).execute(
                card_id="card-1",
                name=" ",
            )
        )


def test_update_card_name_delegates_to_repository():
    repository = FakeTrelloRepository()

    card = asyncio.run(
        UpdateCardNameUseCase(repository).execute(
            card_id="card-1",
            name="New title",
        )
    )

    assert card.name == "New title"
    assert repository.updated_name == {"card_id": "card-1", "name": "New title"}


def test_update_card_description_allows_empty_description():
    repository = FakeTrelloRepository()

    card = asyncio.run(
        UpdateCardDescriptionUseCase(repository).execute(
            card_id="card-1",
            desc="",
        )
    )

    assert card.desc == ""
    assert repository.updated_desc == {"card_id": "card-1", "desc": ""}


def test_archive_card_delegates_to_repository():
    repository = FakeTrelloRepository()

    card = asyncio.run(ArchiveCardUseCase(repository).execute(card_id="card-1"))

    assert card.closed is True
    assert repository.archived_card == "card-1"


def test_set_card_due_date_validates_due():
    with pytest.raises(ValueError, match="Due date is required"):
        asyncio.run(
            SetCardDueDateUseCase(FakeTrelloRepository()).execute(
                card_id="card-1",
                due=" ",
            )
        )


def test_set_card_due_date_delegates_to_repository():
    repository = FakeTrelloRepository()

    card = asyncio.run(
        SetCardDueDateUseCase(repository).execute(
            card_id="card-1",
            due="2026-05-30T09:00:00Z",
        )
    )

    assert card.due == "2026-05-30T09:00:00Z"
    assert repository.due_date == {
        "card_id": "card-1",
        "due": "2026-05-30T09:00:00Z",
    }


def test_search_cards_validates_query():
    with pytest.raises(ValueError, match="Search query is required"):
        asyncio.run(SearchCardsUseCase(FakeTrelloRepository()).execute(query=" "))


def test_search_cards_filters_closed_by_default_and_delegates_options():
    repository = FakeTrelloRepository()

    cards = asyncio.run(
        SearchCardsUseCase(repository).execute(
            query="payment",
            board_id="board-1",
            limit=5,
        )
    )

    assert [card.id for card in cards] == ["card-1"]
    assert repository.search == {"query": "payment", "board_id": "board-1", "limit": 5}


def test_search_cards_can_include_closed():
    cards = asyncio.run(
        SearchCardsUseCase(FakeTrelloRepository()).execute(
            query="payment",
            include_closed=True,
        )
    )

    assert [card.id for card in cards] == ["card-1", "card-2"]


def test_search_cards_validates_limit_range():
    with pytest.raises(ValueError, match="Limit must be between 1 and 100"):
        asyncio.run(
            SearchCardsUseCase(FakeTrelloRepository()).execute(
                query="payment",
                limit=101,
            )
        )
