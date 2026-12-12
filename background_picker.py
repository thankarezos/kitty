import random
import re

COLORS = {
    "1": ("Green",   "#142a20"),
    "2": ("Blue",    "#14243a"),
    "3": ("Purple",  "#281b35"),
    "4": ("Red",     "#351d1d"),
    "5": ("Amber",   "#352b17"),
    "6": ("Teal",    "#153033"),
    "0": ("Default", "#1C1F26"),
}


def main(args):
    print("Choose terminal background:\n")

    for key, (name, color) in COLORS.items():
        r, g, b = bytes.fromhex(color[1:])
        swatch = f"\033[48;2;{r};{g};{b}m    \033[0m"
        print(f"  {key}  {swatch}  {name}")

    print("\n  r  Random color")
    print("  q  Cancel")
    print("  Or enter a custom hex color.")

    while True:
        try:
            choice = input("\nColor: ").strip().lower()
        except (KeyboardInterrupt, EOFError):
            return None

        if choice == "q":
            return None

        if choice == "r":
            return random.choice([
                value[1]
                for key, value in COLORS.items()
                if key != "0"
            ])

        if choice in COLORS:
            return COLORS[choice][1]

        if re.fullmatch(r"#[0-9a-f]{6}", choice):
            return choice

        print("Invalid color. Try again.")


def handle_result(args, answer, target_window_id, boss):
    if not answer:
        return

    window = boss.window_id_map.get(target_window_id)

    if window is None:
        return

    try:
        boss.call_remote_control(window, (
            "set-colors",
            f"background={answer}",
        ))
    except Exception:
        import traceback
        boss.show_error(
            "Background picker",
            traceback.format_exc(),
        )
