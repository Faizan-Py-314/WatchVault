import os
from pathlib import Path

from textual import on, work
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import ListView, OptionList, Static

from api_client import WatchVaultClient
from config import CHARACTERS_DIR, POSTERS_DIR
from content_card import ContentCard
from content_details import ContentDetailScreen
from forms import AddContentModal
from sidebar import Sidebar

BANNER = (
    "[bold #38bdf8]"
    " _       __      __       __  _    __            ____ \n"
    "| |     / /___ _/ /______/ /_| |  / /___ ___  __/ / /_\n"
    "| | /| / / __ `/ __/ ___/ __ \\ | / / __ `/ / / / / __/\n"
    "| |/ |/ / /_/ / /_/ /__/ / / / |/ / /_/ / /_/ / / /_  \n"
    "|__/|__/\\__,_/\\__/\\___/_/ /_/|___/\\__,_/\\__,_/_/\\__/  "
    "[/bold #38bdf8]"
)


class MediaDashboardApp(App):
    CSS_PATH = str(Path(__file__).resolve().parent / "css/dashboard.tcss")
    BINDINGS = [
        ("enter", "open_selected", "View Details"),
        ("a", "add_content", "Add Content"),
        ("r", "refresh_content", "Refresh"),
        ("q", "quit", "Exit"),
    ]

    def __init__(self) -> None:
        super().__init__()
        base_url = os.getenv("WATCHVAULT_API_URL", "http://127.0.0.1:8000")
        token = os.getenv("WATCHVAULT_TOKEN", "")
        self.api = WatchVaultClient(base_url=base_url, token=token)
        self.api_connected = False

        self.all_items: list[dict] = [
            {
                "id": 1,
                "title": "Arcane: League of Legends",
                "categories": "animated",
                "rating": "perfection",
                "time": "2026-11-15",
                "description": "A masterpiece of storytelling and animation in Piltover and Zaun.",
                "image_path": "0614e51222384f5cb7c708adfe463ca2.jpg",
                "characters": [],
            },
            {
                "id": 2,
                "title": "Attack on Titan",
                "categories": "anime",
                "rating": "perfection",
                "time": "2026-09-18",
                "description": "Eren Yeager battles titans and uncovers secrets behind the walls.",
                "image_path": "0614e51222384f5cb7c708adfe463ca2.jpg",
                "characters": [
                    {
                        "name": "Eren Yeager",
                        "protagonist": "main",
                        "description": "Survey corps member who vows to wipe out all Titans.",
                        "image_path": "eren.png",
                    },
                ],
            },
            {
                "id": 3,
                "title": "The Dark Knight",
                "categories": "movie",
                "rating": "go_for_it",
                "time": "2026-08-22",
                "description": "Batman faces the Joker in a battle for Gotham's soul.",
                "image_path": "0614e51222384f5cb7c708adfe463ca2.jpg",
                "characters": [],
            },
        ]
        self.visible_items = list(self.all_items)

    def compose(self) -> ComposeResult:
        yield Static(BANNER, id="banner")
        yield Static(
            "[bold #0f172a on #38bdf8] [F1] Dashboard [/]  "
            "[F2] Browse Content  [F3] Characters  [F4] Add New  [F5] Settings",
            id="nav-tabs",
        )
        yield Static("", id="status-bar")
        with Horizontal(id="body"):
            yield Sidebar(id="sidebar")
            with Vertical(id="main-pane"):
                yield ListView(id="content-list")
        yield Static(
            "[bold][↑↓][/bold] Navigate  |  "
            "[bold][Enter][/bold] View Details  |  "
            "[bold][A][/bold] Add Content  |  "
            "[bold][R][/bold] Refresh  |  "
            "[bold][Q][/bold] Exit",
            id="keybind-bar",
        )

    def on_mount(self) -> None:
        self.query_one("#main-pane").border_title = "★ CONSUMED CONTENT EXPLORER ★"
        self._update_status_bar()
        self.query_one(Sidebar).update_counts(self.all_items)
        self.populate_list(self.all_items)
        self.query_one("#content-list", ListView).focus()
        if self.api.token:
            self.action_refresh_content()

    def _update_status_bar(self) -> None:
        status_text = (
            "[bold green]Connected[/bold green]"
            if self.api_connected
            else "[bold yellow]Offline / Local[/bold yellow]"
        )
        host = self.api.base_url.removeprefix("http://").removeprefix("https://")
        self.query_one("#status-bar", Static).update(
            f"User: [bold]faizan[/bold]  |  "
            f"API: {status_text} ({host})  |  "
            f"Content Count: [bold]{len(self.all_items)}[/bold]"
        )

    def populate_list(self, items: list[dict]) -> None:
        self.visible_items = items
        content_list = self.query_one("#content-list", ListView)
        content_list.clear()
        for item in items:
            content_list.append(ContentCard(item, POSTERS_DIR))

    @work(exclusive=True)
    async def action_refresh_content(self) -> None:
        try:
            items = await self.api.list_content()
        except Exception as exc:
            self.api_connected = False
            self._update_status_bar()
            self.notify(f"API fetch failed: {exc}", severity="warning")
            return

        self.api_connected = True
        for item in items:
            item.setdefault("characters", [])
        self.all_items = items
        self._update_status_bar()
        self.query_one(Sidebar).update_counts(self.all_items)
        self.populate_list(self.all_items)

    def action_add_content(self) -> None:
        self.push_screen(AddContentModal(), self._handle_new_content)

    def _handle_new_content(self, payload: dict | None) -> None:
        if not payload:
            return
        self._submit_content(payload)

    @work(exclusive=True)
    async def _submit_content(self, payload: dict) -> None:
        poster_file: Path | None = payload.get("poster_file")
        if poster_file and not poster_file.exists():
            self.notify(f"Poster not found: {poster_file}", severity="error")
            return

        try:
            created = await self.api.create_content(
                title=payload["title"],
                description=payload["description"],
                categories=payload["categories"],
                rating=payload["rating"],
                poster_file=poster_file,
            )
        except Exception as exc:
            self.api_connected = False
            self._update_status_bar()
            self.notify(f"Failed to save content: {exc}", severity="error")
            return

        self.api_connected = True
        created.setdefault("characters", [])
        self.all_items.insert(0, created)
        self._update_status_bar()
        self.query_one(Sidebar).update_counts(self.all_items)
        self.populate_list(self.all_items)
        self.notify(f"Saved '{created.get('title', payload['title'])}' to database.")

    @on(OptionList.OptionSelected)
    def handle_sidebar_filter(self, event: OptionList.OptionSelected) -> None:
        option_id = event.option.id or ""
        if option_id == "cat:all":
            filtered = self.all_items
        elif option_id.startswith("cat:"):
            category = option_id.split(":", 1)[1]
            filtered = [i for i in self.all_items if i["categories"] == category]
        elif option_id.startswith("rat:"):
            rating = option_id.split(":", 1)[1]
            filtered = [i for i in self.all_items if i["rating"] == rating]
        else:
            filtered = self.all_items

        self.populate_list(filtered)

    @on(ListView.Selected, "#content-list")
    def on_card_selected(self, event: ListView.Selected) -> None:
        self._open_item_at(event.index)

    def action_open_selected(self) -> None:
        content_list = self.query_one("#content-list", ListView)
        if content_list.index is not None:
            self._open_item_at(content_list.index)

    def _open_item_at(self, idx: int) -> None:
        if 0 <= idx < len(self.visible_items):
            self.push_screen(
                ContentDetailScreen(
                    self.visible_items[idx],
                    POSTERS_DIR,
                    CHARACTERS_DIR,
                )
            )


if __name__ == "__main__":
    MediaDashboardApp().run()
