import sys
import random
from PySide6.QtWidgets import (QApplication, QWidget,QLabel,QGridLayout,QVBoxLayout,QMenu,QLayout)
from PySide6.QtGui import (QAction,QActionGroup)
from PySide6.QtCore import Qt,QSize
import string

class Wordle(QWidget): #TODO: Code optimizations needed. WILL BE UPDATED
                        #TODO: Also don't forget the documentation.
                        #TODO: CHECK IF THE INPUT IS A VALID WORD, IF IT IS NOT -> CLEAR IT , ELSE -> GO ON.

    class TableCharObject(QLabel):
        def __init__(self):
            super().__init__()
            self.setObjectName("TableCharItem")
            self.setFixedSize(QSize(40,40))
            self.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def __init__(self):
        super().__init__()
        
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
        self.current_theme = "light"
        self.secret_word = self.select_word()

        print(self.secret_word) 
        
        self.word_tries : int = 5
        self.current_try : int = 0 
        self.current_col : int = 0

        self.word_length : int = len(self.secret_word)

        self.initUI()

    def initUI(self):
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setSpacing(0)
        self.main_layout.setContentsMargins(0,0,0,0)

        self.worlde_grid = self.create_table()

        
        self.context_menu = self.create_context_menu()
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)

        self.main_layout.addLayout(self.worlde_grid)

        self.apply_theme()
        self.setFocus()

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
            action.triggered.connect(lambda checked=False, t=theme: self.set_theme(t))
            game_menu.addAction(action)

        game_menu.addSeparator()

        self.reset_action = QAction("Reset", self)
        self.reset_action.triggered.connect(self.reset_game)

        game_menu.addSeparator()

        self.info_action = QAction("Reveal the Word",self)
        self.info_action.triggered.connect(lambda: self.setInfoText(self.secret_word))

        game_menu.addAction(self.reset_action)
        game_menu.addAction(self.info_action)

        return game_menu

    def setInfoText(self,text = "Reveal the Word"):
        self.info_action.setText(text)


    def create_table(self):
        self.tiles = [[self.TableCharObject() for i in range(self.word_length)] for j in range(self.word_tries)]
        return self.create_grid_layout(array=self.tiles)

    def create_grid_layout(self, array : list[list[TableCharObject]] ) -> QGridLayout:
        grid = QGridLayout()
        grid.setSpacing(5)
        grid.setContentsMargins(10,10,10,10)
        for row_index in range(len(array)):
            for column_index in range(len(array[row_index])):
                grid.addWidget(array[row_index][column_index],row_index,column_index)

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

    def set_theme(self, theme : str) -> None:
        self.current_theme = theme
        self.apply_theme()

    def apply_theme(self):
        QApplication.instance().setStyleSheet(self.THEMES[self.current_theme])

    def reset_game(self) -> None:
        self.secret_word = self.select_word()
        self.setInfoText()
        self.word_length = len(self.secret_word)
        self.current_try = 0
        self.current_col = 0

        self.clear_layout(self.worlde_grid)
        self.main_layout.removeItem(self.worlde_grid)
        self.worlde_grid.deleteLater()
        self.worlde_grid = self.create_table()
        self.main_layout.insertLayout(0, self.worlde_grid)

        self.setFocus()
        self.adjustSize()


    def checkValid(self,guess) -> bool:
        result = False
        with open("all_words.txt","r") as f:
            if guess in [word.strip() for  word in f.readlines()]:
                return True

        return result
    
    def control_word(self) -> None:
 
        if (self.current_try >= self.word_tries) or self.current_col != self.word_length:
            return

        row = self.tiles[self.current_try]
        guess = "".join(tile.text() for tile in row).lower()

        isValidWord = self.checkValid(guess)
        if not isValidWord:
            return

        
        secret = self.secret_word.lower() #This codeline makes sense since the program can't know whether the file had everything in lowercase or not.
        states = ["absent"] * len(secret)
        remaining = list(secret) 

        for i, (g, s) in enumerate(zip(guess, secret)):
            if g == s:
                states[i] = "correct"
                remaining[i] = None

        for i, g in enumerate(guess):
            if states[i] == "correct":
                continue

            if g in remaining:
                states[i] = "present"
                remaining[remaining.index(g)] = None 

        for tile, state in zip(row, states):
            self.set_tile_state(tile, state)


        #Win conditions -> all tiles are stated as "correct" in a row.
        
        if guess == secret:
            print("Won!")
            self.setInfoText(text="Reset to play again!")
        else:
            if self.current_try >= self.word_tries-1:
                print("Lost!")
                self.setInfoText(text=f"Word was {self.secret_word}")
            


        self.current_try += 1
        self.current_col = 0

    def select_word(self) -> str:

        with open("words.txt","r") as f:
            all_ = f.readlines()
            i = 1000
            start = random.randint(0,len(all_)-i)
            while True:
                random_word = random.choice(all_[start:start+i-1]).strip()
                if 3 <= len(random_word) <= 10:
                    break
                continue


        return random_word

    def keyPressEvent(self, event):
        # Game is over (all tries used): ignore typing.
        if self.current_try >= self.word_tries:
            super().keyPressEvent(event)
            return

        key = event.key()
        text = event.text()

        if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.control_word()

        elif key == Qt.Key.Key_Backspace:
            if self.current_col > 0:
                self.current_col -= 1
                tile = self.tiles[self.current_try][self.current_col]
                tile.setText("")
                self.set_tile_state(tile, "")

        # len(text) == 1 matters: "" is "in" every string, so it would otherwise pass the check.
        elif len(text) == 1 and text.lower() in string.ascii_lowercase:
            if self.current_col < self.word_length:
                tile = self.tiles[self.current_try][self.current_col]
                tile.setText(text.upper())
                self.set_tile_state(tile, "filled")
                self.current_col += 1

        else:
            super().keyPressEvent(event)


def main():
    app = QApplication(sys.argv)
    wordle = Wordle()
    wordle.show()
    wordle.setFocus()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
