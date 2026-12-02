import sys
import random
from PySide6.QtWidgets import (QApplication, QWidget,QLabel,QGridLayout,QVBoxLayout,QMenu,QLayout)
from PySide6.QtGui import (QAction,QActionGroup)
from PySide6.QtCore import Qt,QSize,QTimer
import string

class Wordle(QWidget): 

    class TableCharObject(QLabel):
        def __init__(self):
            super().__init__()
            self.setObjectName("TableCharItem")
            self.setFixedSize(QSize(40,40))
            self.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def __init__(self,word_tries : int = 5): # TODO: Avoid hardcoding file paths (lines 21–23).
        super().__init__()
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self.all_words = [word.strip() for word in open("all_words.txt","r").readlines()]

        self.secret_words = [word.strip() for word in open("secret_words.txt","r").readlines()]

        self.THEMES = {
            "dark": """
                QWidget {
                        background-color: hsl(0, 8%, 10%);
                        color:hsl(0,20%,50%);}
                QLabel {
                    background-color: hsl(0, 0%, 20%);
                    border: 2px solid hsl(0,0%,30%);
                    border-radius: 5px;
                    color: hsl(0, 0%, 90%);
                    font-family: "Roboto";
                    font-size: 20px;
                    font-weight: 550;
                }
                QLabel[state="filled"]  { border-color: hsl(0, 0%, 60%); }
                QLabel[state="correct"] { background-color: hsl(120, 70%, 45%); border-color: hsl(120, 70%, 45%); color: hsl(0, 0%, 100%); }
                QLabel[state="present"] { background-color: hsl(46, 55%, 55%); border-color: black; color: hsl(0, 0%, 100%); }
                QLabel[state="absent"]  { background-color: #787c7e; border-color: #787c7e; color: hsl(0, 0%, 100%); }
            """,
            "light": """
                QWidget {
                    background-color: hsl(0, 8%, 90%);
                    color:hsl(0,20%,50%);
                }
                QLabel {
                    background-color: hsl(0, 0%, 75%);
                    border: 2px solid hsl(0,0%,60%);
                    border-radius: 5px;
                    color: hsl(0, 0%, 10%);
                    font-family: "Roboto";
                    font-size: 20px;
                    font-weight: 550;
                }
                QLabel[state="filled"]  { border-color: hsl(0, 0%, 35%); }
                QLabel[state="correct"] { background-color: hsl(120, 70%, 45%); border-color: hsl(120, 70%, 45%); color: hsl(0, 0%, 0%); }
                QLabel[state="present"] { background-color: hsl(46, 55%, 45%); border-color: hsl(46, 55%, 45%); color: hsl(0, 0%, 0%); }
                QLabel[state="absent"]  { background-color: #787c7e; border-color: #787c7e; color: hsl(0, 0%, 0%); }
            """,
        }
        self.current_theme : str = "light"

        self.secret_word : str = self.random_word()
        
        self.word_tries : int = word_tries #Total guess a user can make.

        self.current_try : int = 0 
        self.current_col : int = 0
        self.game_over = False

        self.word_length : int = len(self.secret_word)

        self.initUI()

    def initUI(self):

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setSpacing(0)
        self.main_layout.setContentsMargins(0,0,0,0)

        self.wordle_grid = self.create_grid_layout()

        self.main_layout.addLayout(self.wordle_grid)

        self.context_menu = self.create_context_menu()
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)

        self.apply_theme(self.current_theme)
        self.setFocus()

    #--------About Grid--------
    
    def create_array(self) -> None:
        self.tiles = [[self.TableCharObject() for column in range(self.word_length)] for row in range(self.word_tries)]

    def create_grid_layout(self) -> QGridLayout:
        self.create_array()
        
        return self.fill_grid(
            grid= self.create_grid(),
                       
            array = self.tiles
            )
    
    @staticmethod
    def create_grid() -> QGridLayout:
        grid = QGridLayout()
        grid.setSpacing(5)
        grid.setContentsMargins(10,10,10,10)
        return grid

    @staticmethod
    def fill_grid(grid : QGridLayout,array : list[list]) -> QGridLayout:
        for row_index,row in enumerate(array):
            for column_index,widget in enumerate(row):
                grid.addWidget(widget,row_index,column_index)

        return grid

    @staticmethod
    def clear_layout(layout : QLayout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()
    
    @staticmethod
    def set_tile_state(tile : QLabel, state : str) -> None:
        tile.setProperty("state", state)
        tile.style().unpolish(tile)
        tile.style().polish(tile)
    
    #----------Game Logic----------

    def reset_game(self) -> None:
        self.secret_word = self.random_word()
        self.set_info_text()
        self.game_over = False
        self.word_length = len(self.secret_word)
        self.current_try = 0
        self.current_col = 0

        self.clear_layout(self.wordle_grid)
        self.main_layout.removeItem(self.wordle_grid)
        self.wordle_grid.deleteLater()
        self.wordle_grid = self.create_grid_layout()
        self.main_layout.insertLayout(0, self.wordle_grid)

        self.setFocus()
        QTimer.singleShot(0, self.adjustSize)

    def is_valid_word(self,guess) -> bool:
        boolean = False
        if guess in self.all_words and len(guess) == len(self.secret_word):
            return True

        return boolean
    
    def check_guess(self) -> None: # NOTE: Some parts of this code might be extracted into separate functions.

        row = self.tiles[self.current_try]
        self.guess = "".join(tile.text() for tile in row).lower()

        isValidWord = self.is_valid_word(self.guess)
        if not isValidWord:
            return

        states = ["absent"] * len(self.secret_word)
        remaining = list(self.secret_word) 

        for i, (g, s) in enumerate(zip(self.guess, self.secret_word)):
            if g == s:
                states[i] = "correct"
                remaining[i] = None

        for i, g in enumerate(self.guess):
            if states[i] == "correct":
                continue

            if g in remaining:
                states[i] = "present"
                remaining[remaining.index(g)] = None 

        for tile, state in zip(row, states):
            self.set_tile_state(tile, state)
        
        self.current_try += 1
        self.current_col = 0
        
        self.game_over = self.is_game_over()
        
    def is_game_over(self) -> bool:
        
        if self.guess == self.secret_word:
            self.set_info_text(text="Reset to play again!")
            return True
        
        elif self.current_try >= self.word_tries:
            self.set_info_text(text=f"Word: '{self.secret_word}'")
            return True
        return False
    
    def random_word(self) -> str:
        while True:
            word = random.choice(self.secret_words).strip().lower()
            if word in self.all_words:
                return word

    #----------Input---------

    def keyPressEvent(self, event) -> None: # NOTE: Some parts of this code might be extracted into separate functions.

        if self.game_over:
            super().keyPressEvent(event)
            return
        else:
            key = event.key()
            text = event.text()
            if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                self.check_guess()

            elif key == Qt.Key.Key_Backspace:
                if self.current_col > 0:
                    self.current_col -= 1
                    tile = self.tiles[self.current_try][self.current_col]
                    tile.setText("")
                    self.set_tile_state(tile, "")

            elif len(text) == 1 and text.lower() in string.ascii_lowercase:
                if self.current_col < self.word_length:
                    tile = self.tiles[self.current_try][self.current_col]
                    tile.setText(text.upper())
                    self.set_tile_state(tile, "filled")
                    self.current_col += 1

            else:
                super().keyPressEvent(event)

    #----------Themes--------

    def apply_theme(self,theme: str) -> None:
        QApplication.instance().setStyleSheet(self.THEMES[theme])

    #-----------QMenu---------

    def show_context_menu(self, pos) -> None:
        self.context_menu.exec(self.mapToGlobal(pos))

    def create_context_menu(self) -> QMenu:
        game_menu = QMenu(self)

        
        theme_group = QActionGroup(self)
        theme_group.setExclusive(True)

        self.light_action = QAction("Theme: Light", self)
        self.dark_action = QAction("Theme: Dark", self)

        for action, theme in ((self.light_action, "light"), (self.dark_action, "dark")):
            action.setCheckable(True)
            action.setChecked(self.current_theme == theme)
            theme_group.addAction(action)
            action.triggered.connect(lambda checked=False, t=theme: self.apply_theme(t))
            game_menu.addAction(action)

        game_menu.addSeparator()

        self.reset_action = QAction("Reset", self)
        self.reset_action.triggered.connect(self.reset_game)

        game_menu.addSeparator()

        self.info_action = QAction("Reveal the Word",self)
        self.info_action.triggered.connect(lambda: self.set_info_text(self.secret_word))

        game_menu.addAction(self.reset_action)
        game_menu.addAction(self.info_action)

        return game_menu

    def set_info_text(self,text = "Reveal the Word") -> None:
        self.info_action.setText(text)


def main():
    app = QApplication(sys.argv)
    wordle = Wordle(word_tries=3)
    wordle.show()
    wordle.setFocus()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
