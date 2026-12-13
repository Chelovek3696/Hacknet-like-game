import config


class OutputService:
    """Сервис вывода текста с форматированием"""

    def __init__(self, buffer):
        self.buffer = buffer

    def append(self, text, color=None):
        if color is None:
            color = config.FG
        self.buffer.append(text, color)

    def clear(self):
        self.buffer.clear()

    def error(self, text):
        self.append(text, config.ERROR)

    def success(self, text):
        self.append(text, config.SUCCESS)

    def info(self, text):
        self.append(text, config.DIM)

    def highlight(self, text):
        self.append(text, config.HIGHLIGHT)