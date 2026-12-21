from collections import Counter

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import OptionList, Static
from textual.widgets.option_list import Option


class Sidebar(Vertical):
    """Left navigation & live stats panel matching Content categories and ratings."""

    def compose(self) -> ComposeResult:
        with Vertical(id="nav-box", classes="side-card"):
            yield OptionList(id="category-list")
        with Vertical(id="stats-box", classes="side-card"):
            yield OptionList(id="rating-list")
        with Vertical(id="summary-box", classes="side-card"):
            yield Static("Total: 0", id="total-stat")

    def on_mount(self) -> None:
        self.query_one("#nav-box").border_title = "NAVIGATION & STATS"
        self.query_one("#stats-box").border_title = "RATINGS TIER"
        self.query_one("#summary-box").border_title = "QUICK OVERVIEW"

    def update_counts(self, items: list[dict]) -> None:
        cat_counts = Counter(item["categories"] for item in items)
        rat_counts = Counter(item["rating"] for item in items)

        cat_list = self.query_one("#category-list", OptionList)
        cat_list.clear_options()
        cat_list.add_options([
            Option(f"All Content      ({len(items)})", id="cat:all"),
            Option(f"Movie            ({cat_counts['movie']})", id="cat:movie"),
            Option(f"Series           ({cat_counts['series']})", id="cat:series"),
            Option(f"Anime            ({cat_counts['anime']})", id="cat:anime"),
            Option(f"Animated         ({cat_counts['animated']})", id="cat:animated"),
        ])

        rat_list = self.query_one("#rating-list", OptionList)
        rat_list.clear_options()
        rat_list.add_options([
            Option(f"Perfection       ({rat_counts['perfection']})", id="rat:perfection"),
            Option(f"Go For It        ({rat_counts['go_for_it']})", id="rat:go_for_it"),
            Option(f"Timepass         ({rat_counts['timepass']})", id="rat:timepass"),
            Option(f"Skip             ({rat_counts['skip']})", id="rat:skip"),
        ])

        perfection_pct = int((rat_counts["perfection"] / len(items)) * 100) if items else 0
        self.query_one("#total-stat", Static).update(
            f"Total Consumed: {len(items)}\nPerfection Rate: {perfection_pct}%"
        )
