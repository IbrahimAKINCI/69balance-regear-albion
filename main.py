from ui.main_window import GuildApp
import sys

if __name__ == "__main__":
    try:
        app = GuildApp()
        app.run()
    except KeyboardInterrupt:
        sys.exit(0)


