import pygame
import config


class OutputBuffer:
    # (Оставляем без изменений, код из вашего предыдущего файла)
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
                    if cur: self._lines.append((cur, color))
                    cur = w
            if cur: self._lines.append((cur, color))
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

    def draw(self, buffer, header_text, input_line, cursor_visible, session):
        w, h = self.screen.get_size()
        self.screen.fill(config.BG)

        # 1. Верхняя панель (Header)
        pygame.draw.rect(self.screen, config.PANEL_BG, (0, 0, w, 40))
        pygame.draw.line(self.screen, config.DIM, (0, 40), (w, 40), 1)
        self.screen.blit(self.header_font.render(header_text, True, config.FG), (15, 10))

        # 2. Сайдбар (Справа)
        sb_x = w - config.SIDEBAR_WIDTH
        pygame.draw.rect(self.screen, config.SIDEBAR_BG, (sb_x, 40, config.SIDEBAR_WIDTH, h - 40))
        pygame.draw.line(self.screen, config.DIM, (sb_x, 40), (sb_x, h), 1)

        self._draw_sidebar(sb_x, session)

        # 3. Основной терминал (Слева)
        term_w = w - config.SIDEBAR_WIDTH
        foot = "ESC — выход   TAB — автодополнение   ↑/↓ — история   Ctrl+L — очистить"
        self.screen.blit(self.font.render(foot, True, config.DIM), (15, h - 25))

        top, bottom = 55, h - 35
        max_visible = (bottom - top) // self.line_h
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
            if cx < term_w - 10:
                pygame.draw.rect(self.screen, config.FG, (cx, cy, self.char_w, self.line_h - 4))

        pygame.display.flip()

    def _draw_sidebar(self, sb_x, session):
        # Отрисовка ОЗУ
        y_offset = 60
        self.screen.blit(self.header_font.render("RAM (ОЗУ)", True, config.HIGHLIGHT), (sb_x + 15, y_offset))
        y_offset += 35

        # Полоски ОЗУ
        for i in range(session.ram_max):
            color = config.RAM_COLOR if i < session.ram_used else config.DIM
            pygame.draw.rect(self.screen, color, (sb_x + 15, y_offset + (i * 15), 200, 10))

        y_offset += session.ram_max * 15 + 40

        # Отрисовка текущей цели/миссии
        self.screen.blit(self.header_font.render("АКТИВНАЯ ЦЕЛЬ", True, config.SUCCESS), (sb_x + 15, y_offset))
        y_offset += 35
        if "tutorial_1" not in session.completed_missions:
            self.screen.blit(self.font.render("- Взломать 10.0.0.10", True, config.FG), (sb_x + 15, y_offset))
            self.screen.blit(self.font.render("- Удалить evidence.txt", True, config.FG), (sb_x + 15, y_offset + 20))
        else:
            self.screen.blit(self.font.render("- Обучение завершено", True, config.DIM), (sb_x + 15, y_offset))