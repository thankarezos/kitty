import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path


STATE_FILE = (
    Path(os.environ["XDG_RUNTIME_DIR"])
    / "kitty-last-output.sha256"
)

_approved_text = None


def fingerprint(text):
    return hashlib.sha256(
        text.rstrip("\n").encode("utf-8")
    ).hexdigest()


def notify(title, message, icon="dialog-warning"):
    subprocess.Popen([
        "notify-send",
        "-a", "Kitty",
        "-i", icon,
        "-t", "4000",
        title,
        message
    ])


def filter_paste(text):
    global _approved_text

    # Block copied terminal prompts
    if re.search(r"(?m)^[ \t]*[╭╰]─", text):
        notify(
            "Paste blocked",
            "Clipboard contains a terminal prompt."
        )
        return ""

    # Allow a previously confirmed paste once
    if _approved_text == text:
        _approved_text = None
        return text

    # Confirm pasting previously copied command output
    if STATE_FILE.exists():
        if fingerprint(text) == STATE_FILE.read_text().strip():
            from kitty.fast_data_types import get_boss

            boss = get_boss()
            window = boss.active_window

            if window is None:
                return ""

            def on_choice(choice):
                global _approved_text

                if choice == "p" and not window.destroyed:
                    _approved_text = text

                    try:
                        window.paste_with_actions(text)
                    finally:
                        _approved_text = None

            boss.choose(
                "The clipboard contains copied terminal output.\n\n"
                "How would you like to proceed?",
                on_choice,
                "p:Paste anyway",
                "c:Cancel",
                window=window,
                default="c",
                title="Paste confirmation"
            )

            return ""

    return text


def copy_command_output():
    text = sys.stdin.read()

    if not text:
        return

    subprocess.run(
        ["wl-copy"],
        input=text.encode("utf-8"),
        check=True
    )

    STATE_FILE.write_text(fingerprint(text))

    notify(
        "Command output copied",
        "Pasting into Kitty requires confirmation.",
        "edit-copy"
    )


if __name__ == "__main__":
    copy_command_output()
