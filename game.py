import pygame
import config
from commands import build_registry
from core.input_line import InputLine
from session import Session
from core.terminal import OutputBuffer, TerminalView


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((config.WIDTH, config.HEIGHT))
        pygame.display.set_caption("Hacknet Clone")
        self.clock = pygame.time.Clock()

        self.font = pygame.font.SysFont("consolas,couriernew,monospace", 16)
        self.header_font = pygame.font.SysFont("consolas,couriernew,monospace", 20, bold=True)
        self.view = TerminalView(self.screen, self.font, self.header_font)
        self.buffer = OutputBuffer(self.font, config.WIDTH - 30)

        self.session = Session()
        self.input = InputLine()
        self.commands = build_registry()

        self.cursor_visible = True
        self.cursor_timer = 0
        self.running = True
        self.victory_shown = False
        self._welcome()

    def print(self, text, color=config.FG):
        self.buffer.append(text, color)

    def _welcome(self):
        self.print("=" * 60, config.DIM)
        self.print("  HACKNET CLONE", config.HIGHLIGHT)
        self.print("=" * 60, config.DIM)
        self.print("'help' — команды, 'scan' — поиск машин.", config.DIM)
        self.print("'ls' — что есть на текущем сервере.", config.DIM)
        self.print("", config.DIM)

    def execute_input(self):
        line = self.input.commit()
        self.print(self.session.get_prompt() + line, config.PROMPT)

        parts = line.strip().split()
        if not parts:
            return
        cmd = self.commands.get(parts[0].lower())
        if not cmd:
            self.print(f"Неизвестная команда: {parts[0]}. См. 'help'.", config.ERROR)
            return
        cmd.run(self, parts[1:])

    def autocomplete(self):
        parts = self.input.text.split()
        if not parts or len(parts) > 1:
            return
        prefix = parts[0]
        matches = [c for c in self.commands if c.startswith(prefix)]
        if len(matches) == 1:
            self.input.text = matches[0] + " "
        elif matches:
            self.print("  " + "  ".join(matches), config.DIM)

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return
        if event.type != pygame.KEYDOWN:
            return
        ctrl = bool(event.mod & pygame.KMOD_CTRL)

        if event.key == pygame.K_ESCAPE:
            self.running = False
        elif event.key == pygame.K_RETURN:
            self.execute_input()
        elif event.key == pygame.K_BACKSPACE:
            self.input.backspace()
        elif event.key == pygame.K_UP:
            self.input.prev()
        elif event.key == pygame.K_DOWN:
            self.input.next()
        elif event.key == pygame.K_TAB:
            self.autocomplete()
        elif event.key == pygame.K_l and ctrl:
            self.buffer.clear()
        elif event.unicode and event.unicode.isprintable() and not ctrl:
            self.input.append(event.unicode)

    def update(self, dt):
        self.cursor_timer += dt
        if self.cursor_timer >= 500:
            self.cursor_timer = 0
            self.cursor_visible = not self.cursor_visible

        if self.session.won and not self.victory_shown:
            self.victory_shown = True
            self.print("", config.FG)
            self.print("*" * 60, config.SUCCESS)
            self.print("*  MISSION COMPLETE — флаг найден!", config.SUCCESS)
            self.print("*" * 60, config.SUCCESS)
            self.print("Введите 'exit' для выхода.", config.DIM)

    def render(self):
        # Контроллер сам готовит данные для тупого View
        s = self.session.current_server
        status = "cracked" if s.cracked else ("open" if s.is_open() else "locked")
        header_text = f"{s.name}  [{s.ip}]   ● {status}"

        input_line = self.session.get_prompt() + self.input.text

        self.view.draw(self.buffer, header_text, input_line, self.cursor_visible)

    def run(self):
        while self.running:
            dt = self.clock.tick(config.FPS)
            for event in pygame.event.get():
                self.handle_event(event)
            self.update(dt)
            self.render()
        pygame.quit()