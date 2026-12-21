from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
POSTERS_DIR = PROJECT_ROOT / "backend" / "media" / "posters"
CHARACTERS_DIR = PROJECT_ROOT / "backend" / "media" / "characters"

ROLE_ORDER: dict[str, int] = {
    "main": 0,
    "supporting": 1,
    "side": 2,
    "villain": 3,
}

ROLE_BADGES: dict[str, str] = {
    "main": "[bold cyan][MAIN][/bold cyan]",
    "supporting": "[bold green][SUPPORTING][/bold green]",
    "side": "[bold yellow][SIDE][/bold yellow]",
    "villain": "[bold red][VILLAIN][/bold red]",
}
