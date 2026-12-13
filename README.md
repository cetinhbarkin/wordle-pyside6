# Wordle (PySide6)

Wordle Game built with Python and PySide6, with light/dark themes.

## How to Run

```
pip install -r requirements.txt
python main.py
```

**Note:** These files will be updated after some optimizations are made to the program.

## Word lists

- `all_words.txt`: every word from the source list (1), used to check that a guess is a valid word.
- `secret_words.txt`: commonly used words of 3-10 letters, used to pick the secret word (2).

### Sources

1. [dwyl/english-words](https://github.com/dwyl/english-words) (`words_alpha.txt`)
2. [google-10000-english](https://github.com/first20hours/google-10000-english) (`google-10000-english.txt`), with words shorter than 3 letters removed
