class InputLine:
    def __init__(self):
        self.text = ""
        self.history = []
        self.pos = 0

    def append(self, ch):
        self.text += ch

    def backspace(self):
        self.text = self.text[:-1]

    def commit(self):
        line = self.text
        if line.strip():
            self.history.append(line)
        self.pos = len(self.history)
        self.text = ""
        return line

    def prev(self):
        if self.history:
            self.pos = max(0, self.pos - 1)
            self.text = self.history[self.pos]

    def next(self):
        if self.history:
            self.pos = min(len(self.history), self.pos + 1)
            self.text = "" if self.pos == len(self.history) else self.history[self.pos]