class CommandContext:
    """Интерфейс для команд — заменяет прямой доступ к Game"""

    def __init__(self, session, output_service):
        self.session = session
        self.output = output_service
        self.running = True

    def print(self, text, color=None):
        self.output.append(text, color)

    def stop(self):
        self.running = False