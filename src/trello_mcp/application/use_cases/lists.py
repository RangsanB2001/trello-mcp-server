from trello_mcp.domain.entities import TrelloList
from trello_mcp.domain.repositories import TrelloRepository


class ListListsUseCase:
    def __init__(self, repository: TrelloRepository):
        self.repository = repository

    async def execute(
        self,
        board_id: str,
        include_closed: bool = False,
    ) -> list[TrelloList]:
        lists = await self.repository.list_lists(board_id)
        if include_closed:
            return lists
        return [item for item in lists if not item.closed]
