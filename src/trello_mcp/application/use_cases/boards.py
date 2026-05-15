from trello_mcp.domain.entities import Board
from trello_mcp.domain.repositories import TrelloRepository


class ListBoardsUseCase:
    def __init__(self, repository: TrelloRepository):
        self.repository = repository

    async def execute(self, include_closed: bool = False) -> list[Board]:
        boards = await self.repository.list_boards()
        if include_closed:
            return boards
        return [board for board in boards if not board.closed]
