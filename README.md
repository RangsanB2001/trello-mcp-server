# Trello MCP Server

Python MCP server for Trello, built with Clean Architecture so MCP tools, use cases, domain contracts, and Trello API infrastructure stay separate.

## Tools

- `trello_list_boards`
- `trello_list_lists`
- `trello_list_cards`
- `trello_create_card`
- `trello_move_card`
- `trello_add_comment`
- `trello_update_card_name`
- `trello_update_card_description`
- `trello_archive_card`
- `trello_set_card_due_date`
- `trello_search_cards`

## Architecture

```text
MCP tools
  -> application use cases
  -> domain repository protocol
  -> Trello API repository
  -> Trello REST API
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
copy .env.example .env
```

Fill in `.env`:

```env
TRELLO_API_KEY=your_trello_api_key
TRELLO_TOKEN=your_trello_token
TRELLO_BASE_URL=https://api.trello.com/1
```

Do not commit `.env`; it contains credentials.

## Run

```bash
trello-mcp
```

Or:

```bash
python -m trello_mcp.main
```

## MCP Client Config

Use the Python executable from your virtual environment and point the client at this package:

```json
{
  "mcpServers": {
    "trello": {
      "command": "C:\\absolute\\path\\to\\trello-mcp-server\\.venv\\Scripts\\python.exe",
      "args": ["-m", "trello_mcp.main"],
      "cwd": "C:\\absolute\\path\\to\\trello-mcp-server",
      "env": {
        "TRELLO_API_KEY": "your_trello_api_key",
        "TRELLO_TOKEN": "your_trello_token",
        "TRELLO_BASE_URL": "https://api.trello.com/1"
      }
    }
  }
}
```

## Feature Status

```text
v0.1
- list boards
- list lists
- list cards
- create card
- move card
- add comment

v0.2
- update card title
- update card description
- archive card
- set due date
- search cards
```

## Adding Features

To add another feature such as labels, members, checklists, or attachments:

1. Add a method to `TrelloRepository`.
2. Add a use case in `application/use_cases`.
3. Implement the method in `TrelloApiRepository`.
4. Register a new tool in `presentation/mcp/server.py`.

This keeps MCP-specific code at the edge and Trello behavior testable without a live MCP client.
