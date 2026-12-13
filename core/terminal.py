import pygame
import config


class OutputBuffer:
    def __init__(self, font, max_width, max_lines=config.MAX_OUTPUT_LINES):
        self.font = font
        self.max_width = max_width
        self.max_lines = max_lines
        self._lines = []

    def append(self, text, color=config.FG):
        for paragraph in text.split("\n"):
            if not paragraph:
                self._lines.append(("", color))
                continue
            cur = ""
            for w in paragraph.split(" "):
                test = f"{cur} {w}" if cur else w
                if self.font.size(test)[0] <= self.max_width:
                    cur = test
                else:
                    if cur:
                        self._lines.append((cur, color))
                    cur = w
            if cur:
                self._lines.append((cur, color))

        if len(self._lines) > self.max_lines:
            self._lines = self._lines[-self.max_lines:]

    def clear(self):
        self._lines.clear()

    @property
    def lines(self):
        return self._lines


class TerminalView:
    def __init__(self, screen, font, header_font):
        self.screen = screen
        self.font = font
        self.header_font = header_font
        self.line_h = font.get_linesize()
        self.char_w = font.size("M")[0]

    def draw(self, game, buffer, cursor_visible):
        w, h = self.screen.get_size()
        self.screen.fill(config.BG)

        pygame.draw.rect(self.screen, config.PANEL_BG, (0, 0, w, 40))
        pygame.draw.line(self.screen, config.DIM, (0, 40), (w, 40), 1)

        s = game.session.current_server                     # ← через Session
        title = f"{s.name}  [{s.ip}]"
        if s.cracked:
            title += "   ● cracked"
        elif s.is_open():
            title += "   ● open"
        else:
            title += "   ● locked"
        self.screen.blit(self.header_font.render(title, True, config.FG), (15, 10))

        foot = "ESC — выход   TAB — автодополнение   ↑/↓ — история   Ctrl+L — очистить"
        self.screen.blit(self.font.render(foot, True, config.DIM), (15, h - 25))

        top, bottom = 55, h - 35
        max_visible = (bottom - top) // self.line_h

        input_line = game.prompt_str() + game.input.text      # ← через InputLine
        all_lines = buffer.lines + [(input_line, config.PROMPT)]
        visible = all_lines[-max_visible:] if len(all_lines) > max_visible else all_lines

        y = top
        for text, color in visible:
            if text:
                self.screen.blit(self.font.render(text, True, color), (15, y))
            y += self.line_h

        if cursor_visible:
            cx = 15 + self.font.size(input_line)[0]
            cy = y - self.line_h + 2
            if cx < w - 10:
                pygame.draw.rect(self.screen, config.FG,
                                 (cx, cy, self.char_w, self.line_h - 4))

        pygame.display.flip()