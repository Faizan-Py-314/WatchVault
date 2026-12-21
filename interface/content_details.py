from pathlib import Path

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import Screen
from textual.widgets import Footer, Label, Static
from textual_image.widget import Image
from character_row import CharacterRow
from config import ROLE_ORDER


class ContentDetailScreen(Screen):
    BINDINGS = [
        ("escape", "app.pop_screen", "Back to List"),
        ("p", "toggle_poster_focus", "Fullscreen Poster"),
    ]

    CSS_PATH = "css/content_details.tcss"

    def __init__(self, item: dict, posters_dir: Path, characters_dir: Path) -> None:
        super().__init__()
        self.item = item
        self.posters_dir = posters_dir
        self.characters_dir = characters_dir
        self._poster_only = False

    def compose(self) -> ComposeResult:
        title = self.item.get("title", "Untitled")
        category = str(self.item.get("categories", "")).capitalize()
        rating = str(self.item.get("rating", ""))
        item_id = self.item.get("id", "?")
        desc = self.item.get("description", "No description provided.")
        raw_poster = self.item.get("image_path") or self.item.get("image_file") or ""
        poster_file = self.posters_dir / Path(raw_poster).name if raw_poster else None

        characters = sorted(
            self.item.get("characters", []),
            key=lambda c: ROLE_ORDER.get(str(c.get("protagonist", "side")).lower(), 99),
        )

        yield Static(
            f"[bold #38bdf8]MEDIA TRACKER[/bold #38bdf8] | "
            f"Content: [bold]{category}[/bold] | ID: [bold]{item_id}[/bold] | "
            f"Title: [bold]{title}[/bold]"
        , id="top-status")

        with Horizontal(id="detail-main"):
            with Vertical(id="left-pane"):
                with Vertical(id="poster-panel"):
                    if poster_file and poster_file.exists():
                        yield Image(poster_file, id="poster-img")
                    else:
                        yield Static(f"[yellow]Poster not found:[/yellow]\n{poster_file}")
                    yield Static(
                        f"[media/posters/{Path(raw_poster).name}]" if raw_poster else "[no poster]",
                        id="poster-caption",
                    )

                with Vertical(id="meta-panel"):
                    yield Label(f"[bold #38bdf8]TITLE:[/bold #38bdf8] {title}")
                    yield Static(f"[bold #38bdf8]CATEGORY:[/bold #38bdf8] {category}")
                    yield Static(f"[bold #38bdf8]RATING:[/bold #38bdf8] {rating.capitalize()} ({rating})")
                    yield Static(f"[bold #38bdf8]DESCRIPTION:[/bold #38bdf8] {desc}")

            with Vertical(id="right-pane"):
                yield Static(
                    "List of characters in this content, sorted by protagonistRoles (Main, Supporting, Side, Villain):",
                    id="char-intro",
                )
                with VerticalScroll(id="char-scroll"):
                    if characters:
                        for idx, char in enumerate(characters, start=1):
                            yield CharacterRow(idx, char, self.characters_dir)
                    else:
                        yield Static("[dim]No characters added for this content yet.[/dim]")

        yield Static(
            "[bold][Esc][/bold] Back to List  |  "
            "[bold][P][/bold] Toggle Poster Focus  |  "
            "[bold][↑/↓][/bold] Scroll Characters",
            id="keybind-bar",
        )
        yield Footer()

    def on_mount(self) -> None:
        self.query_one("#poster-panel").border_title = "CONTENT POSTER"
        self.query_one("#right-pane").border_title = "CHARACTERS REGISTRY (Protagonist Roles)"

    def action_toggle_poster_focus(self) -> None:
        self._poster_only = not self._poster_only
        self.query_one("#meta-panel").display = not self._poster_only
        self.query_one("#right-pane").display = not self._poster_only
        self.query_one("#left-pane").styles.width = "100%" if self._poster_only else 44
