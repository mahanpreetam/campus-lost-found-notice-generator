# Campus Lost-and-Found Notice Generator

Turn a few details about a lost or found item into an editable campus notice. The app runs Qwen 2.5 locally through Ollama. You review the text and choose where to share it.

## Run on Windows

Install Python 3.12 and [Ollama](https://ollama.com/download), then open Ollama. Open the project folder in VS Code and run these commands in the terminal.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
ollama pull qwen2.5:1.5b
.\.venv\Scripts\python.exe -m streamlit run app.py
```

After setup, open Ollama and repeat only the last command. Follow the local URL in the terminal. The app uses no external API key.

## Try a notice

1. Select **Lost** and enter “Blue water bottle outside the computer lab after lunch”.
2. Click **Generate notice**. Check the item, place and time in the editable draft.
3. Switch to **Found** and generate again. The closing message now asks the owner to describe a distinguishing feature.
4. Review the draft before copying it. Leave one identifying detail private to help verify ownership.

### Example draft for Lost

> **Lost item on campus**
>
> I lost a blue water bottle outside the computer lab after lunch.
>
> If you have seen an item matching this description, please reply with where and when you saw it. If you picked it up, please let me know so we can arrange its return.

The model's wording can vary. Correct any added or inaccurate details before sharing.

## How it works

- Streamlit collects the notice type and description. Python checks for blank input and obvious conflicts such as selecting Lost and typing “I found”.
- Python sends instructions and the description to the local Ollama chat endpoint at `http://localhost:11434/api/chat`. Qwen writes the body paragraph.
- Python adds a heading and a closing request based on the selected notice type. Streamlit keeps the editable draft in session state and flags an earlier draft if a changed submission fails.

The app does not publish posts, match items or maintain a database. Keep the browser session open until you copy your text.

## Troubleshooting

| Symptom | What to do |
| --- | --- |
| Missing ScriptRunContext | Start with the Streamlit command above instead of running the Python file directly. |
| Cannot reach Ollama | Open Ollama on the computer running Streamlit. |
| Model unavailable | Run `ollama pull qwen2.5:1.5b` and check `ollama list`. |
| Generation timed out | Try `ollama run qwen2.5:1.5b` to check whether the model loads, then retry. |

## Tests

Run `.\.venv\Scripts\python.exe -m unittest -v` in the project folder. The tests simulate Ollama responses and do not need the model downloaded.

## Author

Preetam Mahanna · MCA · Dayananda Sagar University
