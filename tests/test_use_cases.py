import asyncio

import pytest

from trello_mcp.application.use_cases.boards import ListBoardsUseCase
from trello_mcp.application.use_cases.cards import (
    AddCommentUseCase,
    CreateCardUseCase,
    ListCardsUseCase,
    MoveCardUseCase,
)
from trello_mcp.application.use_cases.lists import ListListsUseCase
from trello_mcp.domain.entities import Board, Card, TrelloList


class FakeTrelloRepository:
    def __init__(self):
        self.created_card = None
        self.moved_card = None
        self.comment = None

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
