from dataclasses import asdict
from typing import Any

from mcp.server.fastmcp import FastMCP

from trello_mcp.application.use_cases.boards import ListBoardsUseCase
from trello_mcp.application.use_cases.cards import (
    AddCommentUseCase,
    CreateCardUseCase,
    ListCardsUseCase,
    MoveCardUseCase,
)
from trello_mcp.application.use_cases.lists import ListListsUseCase
from trello_mcp.config import Settings
from trello_mcp.infrastructure.trello.client import TrelloClient
from trello_mcp.infrastructure.trello.repository import TrelloApiRepository


def create_mcp_server(settings: Settings) -> FastMCP:
    mcp = FastMCP("trello-mcp-server")

    client = TrelloClient(
        base_url=settings.trello_base_url,
        api_key=settings.trello_api_key,
        token=settings.trello_token,
    )
    repository = TrelloApiRepository(client)

    list_boards_use_case = ListBoardsUseCase(repository)
    list_lists_use_case = ListListsUseCase(repository)
    list_cards_use_case = ListCardsUseCase(repository)
    create_card_use_case = CreateCardUseCase(repository)
    move_card_use_case = MoveCardUseCase(repository)
    add_comment_use_case = AddCommentUseCase(repository)

    @mcp.tool()
    async def trello_list_boards(include_closed: bool = False) -> list[dict[str, Any]]:
        """List Trello boards for the authenticated user."""
        boards = await list_boards_use_case.execute(include_closed=include_closed)
        return [asdict(board) for board in boards]

    @mcp.tool()
    async def trello_list_lists(
        board_id: str,
        include_closed: bool = False,
    ) -> list[dict[str, Any]]:
        """List Trello lists in a board."""
        lists = await list_lists_use_case.execute(
            board_id=board_id,
            include_closed=include_closed,
        )
        return [asdict(item) for item in lists]

    @mcp.tool()
    async def trello_list_cards(
        list_id: str,
        include_closed: bool = False,
    ) -> list[dict[str, Any]]:
        """List Trello cards in a list."""
        cards = await list_cards_use_case.execute(
            list_id=list_id,
            include_closed=include_closed,
        )
        return [asdict(card) for card in cards]

    @mcp.tool()
    async def trello_create_card(
        list_id: str,
        name: str,
        desc: str | None = None,
    ) -> dict[str, Any]:
        """Create a Trello card in a list."""
        card = await create_card_use_case.execute(
            list_id=list_id,
            name=name,
            desc=desc,
        )
        return asdict(card)

    @mcp.tool()
    async def trello_move_card(
        card_id: str,
        target_list_id: str,
    ) -> dict[str, Any]:
        """Move a Trello card to another list."""
        card = await move_card_use_case.execute(
            card_id=card_id,
            target_list_id=target_list_id,
        )
        return asdict(card)

    @mcp.tool()
    async def trello_add_comment(
        card_id: str,
        comment: str,
    ) -> dict[str, Any]:
        """Add a comment to a Trello card."""
        return await add_comment_use_case.execute(
            card_id=card_id,
            comment=comment,
        )

    return mcp
