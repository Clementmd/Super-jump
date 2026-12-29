import os

os.environ.setdefault("SDL_VIDEO_X11_WMCLASS", "super-jump")

from super_jump.game import Game


if __name__ == "__main__":
    Game().run()
