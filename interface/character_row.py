from pathlib import Path

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Label, Static
from textual_image.widget import Image
from config import ROLE_BADGES


class CharacterRow(Horizontal):
    """Multi-line character entry with thumbnail, role badge, and description."""

    DEFAULT_CSS = (Path(__file__).parent / "css/character_row.tcss").read_text()

    def __init__(self, index: int, char: dict, characters_dir: Path) -> None:
        super().__init__()
        self.index = index
        self.char = char
        self.characters_dir = characters_dir

    def compose(self) -> ComposeResult:
        role = str(self.char.get("protagonist", "side")).lower()
        badge = ROLE_BADGES.get(role, f"[bold][{role.upper()}][/bold]")
        name = self.char.get("name", "Unknown")
        desc = self.char.get("description", "No description.")
        raw_img = self.char.get("image_path") or self.char.get("image_file") or ""

        yield Static(str(self.index), classes="char-num")

        with Vertical(classes="char-thumb-box"):
            if raw_img:
                img_path = self.characters_dir / Path(raw_img).name
                if img_path.exists():
                    yield Image(img_path)
                else:
                    yield Static("[dim]no img[/dim]")
            else:
                yield Static("[dim]no img[/dim]")

        with Vertical(classes="char-meta"):
            yield Label(f"{badge} [bold white]{name}[/bold white]")
            yield Static(f"[#cbd5e1]{desc}[/#cbd5e1]")
            if raw_img:
                yield Static(f"[dim][{raw_img}][/dim]")
