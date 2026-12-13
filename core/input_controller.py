class InputController:
    """Контроллер ввода: обработка клавиатуры, история, автодополнение"""

    def __init__(self):
        self.text = ""
        self.history = []
        self.history_pos = 0

    def append(self, ch):
        self.text += ch

    def backspace(self):
        self.text = self.text[:-1]

    def commit(self):
        line = self.text
        if line.strip():
            self.history.append(line)
        self.history_pos = len(self.history)
        self.text = ""
        return line

    def prev_history(self):
        if self.history:
            self.history_pos = max(0, self.history_pos - 1)
            self.text = self.history[self.history_pos]

    def next_history(self):
        if self.history:
            self.history_pos = min(len(self.history), self.history_pos + 1)
            self.text = "" if self.history_pos == len(self.history) else self.history[self.history_pos]

    def autocomplete(self, commands):
        parts = self.text.split()
        if not parts or len(parts) > 1:
            return None, []

        prefix = parts[0]
        matches = [c for c in commands if c.startswith(prefix)]

        if len(matches) == 1:
            self.text = matches[0] + " "
            return matches[0], []
        elif matches:
            return None, matches
        return None, []

    def clear(self):
        self.text = ""