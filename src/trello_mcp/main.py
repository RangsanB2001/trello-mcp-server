from dotenv import load_dotenv

from trello_mcp.config import get_settings
from trello_mcp.presentation.mcp.server import create_mcp_server


def main() -> None:
    load_dotenv()
    settings = get_settings()
    mcp = create_mcp_server(settings)
    mcp.run()


if __name__ == "__main__":
    main()
