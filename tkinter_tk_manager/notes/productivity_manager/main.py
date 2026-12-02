"""Entry point.

    python main.py
"""

from app import ProductivityApp


def main() -> None:
    app = ProductivityApp()
    app.mainloop()


if __name__ == "__main__":
    main()
