from pathlib import Path
from textual import on
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Label, Select, TextArea

CATEGORIES = [("Movie", "movie"), ("Series", "series"), ("Anime", "anime"), ("Animated", "animated")]
RATINGS = [("Skip", "skip"), ("Timepass", "timepass"), ("Go For It", "go_for_it"), ("Perfection", "perfection")]
ROLES = [("Main", "main"), ("Supporting", "supporting"), ("Side", "side"), ("Villain", "villain")]


class AddContentModal(ModalScreen[dict | None]):
    BINDINGS = [("escape", "cancel", "Cancel")]

    def compose(self) -> ComposeResult:
        with Vertical(id="modal-box"):
            yield Label("[b]Add Consumed Content[/b]")
            yield Input(placeholder="Title", id="title")
            yield Select(CATEGORIES, value="anime", id="categories")
            yield Select(RATINGS, value="perfection", id="rating")
            yield TextArea(id="description")
            yield Input(placeholder="Poster image path (optional)", id="poster_path")
            with Horizontal():
                yield Button("Save", variant="primary", id="save")
                yield Button("Cancel", id="cancel")

    @on(Button.Pressed, "#cancel")
    def action_cancel(self) -> None:
        self.dismiss(None)

    @on(Button.Pressed, "#save")
    def save(self) -> None:
        title = self.query_one("#title", Input).value.strip()
        desc = self.query_one("#description", TextArea).text.strip()
        poster = self.query_one("#poster_path", Input).value.strip()
        if not title:
            return
        self.dismiss({
            "title": title,
            "description": desc,
            "categories": str(self.query_one("#categories", Select).value),
            "rating": str(self.query_one("#rating", Select).value),
            "poster_file": Path(poster).expanduser() if poster else None,
        })


class AddCharacterModal(ModalScreen[dict | None]):
    BINDINGS = [("escape", "cancel", "Cancel")]

    def compose(self) -> ComposeResult:
        with Vertical(id="modal-box"):
            yield Label("[b]Add Character[/b]")
            yield Input(placeholder="Character name", id="name")
            yield Select(ROLES, value="main", id="protagonist")
            yield TextArea(id="description")
            yield Input(placeholder="Avatar image path (optional)", id="avatar_path")
            with Horizontal():
                yield Button("Save", variant="primary", id="save")
                yield Button("Cancel", id="cancel")

    @on(Button.Pressed, "#cancel")
    def action_cancel(self) -> None:
        self.dismiss(None)

    @on(Button.Pressed, "#save")
    def save(self) -> None:
        name = self.query_one("#name", Input).value.strip()
        desc = self.query_one("#description", TextArea).text.strip()
        avatar = self.query_one("#avatar_path", Input).value.strip()
        if not name:
            return
        self.dismiss({
            "name": name,
            "protagonist": str(self.query_one("#protagonist", Select).value),
            "description": desc,
            "avatar_file": Path(avatar).expanduser() if avatar else None,
        })
