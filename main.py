import os

LINE = "Sorry, I saw the reminder, nodded like we had an understanding, then betrayed us both."


def main():
    output_dir = "/output"
    os.makedirs(output_dir, exist_ok=True)
    try:
        os.chmod(output_dir, 0o755)
    except OSError:
        pass
    output_path = os.path.join(output_dir, "entry.txt")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(LINE + "\n")
    try:
        os.chmod(output_path, 0o644)
    except OSError:
        pass


if __name__ == "__main__":
    main()
