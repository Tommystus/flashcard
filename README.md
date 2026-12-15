Javascript based html flashcard for learning Japanese words from Duolingo

Page links:
- [Flashcard](https://tommystus.github.io/flashcard/jpflashcards_sheet.html) from Google-Sheet
- [Both](https://tommystus.github.io/flashcard/jpflashcards.html) Katakana and Kanji practice
- [Katakana](https://tommystus.github.io/flashcard/katakanaflashcards.html)
- Unit 6 [Kanji](https://tommystus.github.io/flashcard/unit6flashcards.html)

## Tools

### Google Sheet to Vocabulary JSON Converter

`sheet_to_vocab_json.py` downloads vocabulary data from a Google Sheet and converts it into a JSON file matching the schema of `vocab_datetime.json` (picking only required columns: `kanji`, `hiragana`, `romaji`, `definition`, and `example`, while ignoring extra sheet columns like `Time` or `Comment`).

#### Usage

Run with default settings:
```bash
python sheet_to_vocab_json.py
```
This fetches the default Google Sheet, uses `vocab_datetime.json` as the column schema template, and writes output to `vocab_output.json`.

#### Custom Options

```bash
# Specify a custom output file
python sheet_to_vocab_json.py --output vocab_mydeck.json

# Specify a different Google Sheet URL or template
python sheet_to_vocab_json.py --url "<GOOGLE_SHEET_URL>" --template vocab_datetime.json --output my_vocab.json
```

## Testing
Run a local python web server to test these applications.
```
python -m http.server 8001
#start as popup window:
Start-Process python -ArgumentList "-m http.server 8001"
#start detached:
Start-Process python -ArgumentList "-m", "http.server", "8001" -WindowStyle Hidden -PassThru
#Find the process later to kill it
Get-Process -Id (Get-NetTCPConnection -LocalPort 8000 -State Listen).OwningProcess
#confirm
Get-Process | Where-Object {$_.Name -eq "python" }
Stop-Process -Id <PID> -Force
#one step
Stop-Process -Id (Get-NetTCPConnection -LocalPort 8000 -State Listen).OwningProcess -Force
```

