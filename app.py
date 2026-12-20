import json
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import streamlit as st

MODEL = "qwen2.5:1.5b"
ENDPOINT = "http://localhost:11434/api/chat"
PROMPT = (
    "Write the body of a detailed campus notice in the first person. "
    "Explain what I lost or found and describe the circumstances in natural "
    "sentences. Use every supplied identifying feature, place and time. "
    "Keep uncertainty such as 'possibly'. If details are sparse, be concise. "
    "Do not add a date, brand, owner, office, phone number, email, pickup "
    "location or event that the writer did not supply. Output only the "
    "factual body paragraph. The app adds the heading and reply instructions."
)


def validate(role, description):
    if not description.strip():
        return "Enter a short description of the item."
    opposite = "lost" if role == "Found" else "found"
    if re.match(rf"^\s*(?:I\s+)?{opposite}\b", description, re.I):
        return "Check the selected role and the first words of your note."
    return ""


def generate(role, description):
    payload = {
        "model": MODEL,
        "stream": False,
        "options": {"temperature": 0.2, "num_predict": 256},
        "messages": [
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": f"{role}: {description}"},
        ],
    }
    request = Request(ENDPOINT, data=json.dumps(payload).encode(),
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=120) as response:
        text = json.load(response)["message"]["content"].strip()
    if not text:
        raise ValueError("The model returned an empty notice.")
    if role == "Lost":
        heading = "Lost item on campus"
        request_text = (
            "If you have seen an item matching this description, please reply "
            "with where and when you saw it. If you picked it up, please let "
            "me know so we can arrange its return."
        )
    else:
        heading = "Found item on campus"
        request_text = (
            "If you think this item belongs to you, please reply with a "
            "distinguishing detail so I can confirm it is yours. Once we "
            "confirm a match, we can arrange its return."
        )
    return f"{heading}\n\n{text}\n\n{request_text}"


def main():
    st.title("Campus Lost-and-Found Notice Generator")
    with st.form("notice_input"):
        role = st.radio("Notice type", ["Lost", "Found"], index=1,
                        horizontal=True)
        description = st.text_area(
            "Describe the item",
            value="Blue water bottle outside the computer lab after lunch",
            help="For a more specific notice, add any known markings, size, material, time or location.",
        )
        submitted = st.form_submit_button("Generate notice")
    source = (role, description.strip())

    if submitted:
        problem = validate(*source)
        if problem:
            st.warning(problem)
        else:
            try:
                with st.spinner("Ollama is writing your notice. The first request can take longer."):
                    draft = generate(*source)
            except HTTPError as error:
                if error.code == 404:
                    st.error("Model unavailable. In a terminal run: ollama pull qwen2.5:1.5b")
                else:
                    st.error(f"Ollama returned HTTP {error.code}. "
                             "Test the model in a terminal: ollama run qwen2.5:1.5b")
            except TimeoutError:
                st.error("Ollama took over two minutes. Try the model directly "
                         "in a terminal: ollama run qwen2.5:1.5b")
            except (URLError, OSError):
                st.error("Cannot reach Ollama on localhost:11434. Open Ollama "
                         "from the Windows Start menu and click Generate notice again.")
            except (ValueError, KeyError, TypeError, AttributeError):
                st.error("Ollama returned no usable notice. Try generating again.")
            else:
                st.session_state["draft"] = draft
                st.session_state["draft_source"] = source

    if "draft" in st.session_state:
        if st.session_state["draft_source"] != source:
            st.info("This draft uses your earlier description or role.")
        st.text_area("Review, edit and copy your notice", key="draft", height=260)


if __name__ == "__main__":
    main()
