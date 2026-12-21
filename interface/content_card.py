from pathlib import Path

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Label, ListItem, Static
from textual_image.widget import Image

RATING_META: dict[str, tuple[str, str]] = {
    "perfection": ("🏆 Perfection", "[bold yellow]━━━━━━━━[/bold yellow][dim]━━[/dim]"),
    "go_for_it": ("🔥 Go For It", "[bold #38bdf8]━━━━━━[/bold #38bdf8][dim]━━━━[/dim]"),
    "timepass": ("🍿 Timepass", "[bold green]━━━━[/bold green][dim]━━━━━━[/dim]"),
    "skip": ("⏭ Skip", "[bold red]━━[/bold red][dim]━━━━━━━━[/dim]"),
}


class ContentCard(ListItem):
    """Single card row in the Consumed Content Explorer."""

    DEFAULT_CSS = """
    ContentCard {
        height: auto;
        padding: 0 1;
        margin: 0;
        border-bottom: solid #263248;
        background: transparent;
    }

    ContentCard:hover {
        background: #162238;
    }

    ContentCard.-highlight {
        background: #1e2f4d;
        border-left: thick #38bdf8;
    }

    ContentCard .card-row {
        height: auto;
    }

    ContentCard .card-thumb {
        width: 12;
        height: 6;
        margin-right: 1;
    }

    ContentCard Image {
        width: 11;
        height: 6;
    }

    ContentCard .card-body {
        width: 1fr;
        height: auto;
    }

    ContentCard .card-right {
        width: 14;
        height: auto;
        content-align: right top;
    }
    """

    def __init__(self, item: dict, posters_dir: Path) -> None:
        super().__init__()
        self.item = item
        self.posters_dir = posters_dir

    def compose(self) -> ComposeResult:
        title = self.item.get("title", "Untitled")
        cat = str(self.item.get("categories", "")).upper()
        rating_key = str(self.item.get("rating", "timepass")).lower()
        rating_label, rating_bar = RATING_META.get(
            rating_key, (rating_key.capitalize(), "[dim]━━━━━━━━━━[/dim]")
        )
        desc = self.item.get("description", "No description provided.")
        if len(desc) > 68:
            desc = desc[:65].rstrip() + "..."

        date_str = str(self.item.get("time", "2026-12-19"))[:10]
        raw_img = self.item.get("image_path") or self.item.get("image_file") or ""

        with Horizontal(classes="card-row"):
            with Vertical(classes="card-thumb"):
                if raw_img:
                    img_path = self.posters_dir / Path(raw_img).name
                    if img_path.exists():
                        yield Image(img_path)
                    else:
                        yield Static("[dim]no poster[/dim]")
                else:
                    yield Static("[dim]no poster[/dim]")

            with Vertical(classes="card-body"):
                yield Label(f"[bold white]{title}[/bold white]")
                yield Static(
                    f"[bold #38bdf8][{cat}][/bold #38bdf8]  [{rating_label}]"
                )
                yield Static(f"[#94a3b8]{desc}[/#94a3b8]")

            with Vertical(classes="card-right"):
                yield Static(f"[#cbd5e1]{date_str}[/#cbd5e1]")
                yield Static(rating_bar)
