import random
import re

COLORS = {
    "1": ("Green",  "#142a20"),
    "2": ("Blue",   "#14243a"),
    "3": ("Purple", "#281b35"),
    "4": ("Red",    "#351d1d"),
    "5": ("Amber",  "#352b17"),
    "6": ("Teal",   "#153033"),
    "0": ("Default", "#1C1F26"),
}


def main(args):
    print("Choose terminal background:\n")

    for key, (name, color) in COLORS.items():
        rgb = tuple(bytes.fromhex(color[1:]))
        swatch = f"\033[48;2;{rgb[0]};{rgb[1]};{rgb[2]}m    \033[0m"
        print(f"  {key}  {swatch}  {name}")

    print("\n  r  Random color")
    print("  Or enter a custom hex color.")

    choice = input("\nColor: ").strip()

    if choice == "r":
        return random.choice([
            v[1] for k, v in COLORS.items() if k != "0"
        ])

    if choice in COLORS:
        return COLORS[choice][1]

    if re.fullmatch(r"#[0-9a-fA-F]{6}", choice):
        return choice

    return ""


def handle_result(args, answer, target_window_id, boss):
    window = boss.window_id_map.get(target_window_id)

    if window and answer:
        boss.call_remote_control(window, (
            "set-colors",
            f"--match=id:{target_window_id}",
            f"background={answer}",
        ))
