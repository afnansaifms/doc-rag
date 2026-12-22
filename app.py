import io
import json
import re
import tempfile
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="DocRAG", page_icon="📄", layout="wide")

from core.extractor import extract
from core.highlight import highlight
from core.loader import load_pages
from core.ocr import ocr_page
from core.photo import extract_photo
from core.rag import answer

s = st.session_state
s.setdefault("messages", [])
s.setdefault("docs", {})    # file name -> OCR text
s.setdefault("photos", {})  # file name -> PNG bytes
s.setdefault("pages", {})   # file name -> page images


def process(file):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / Path(file.name).name
        path.write_bytes(file.getvalue())
        pages = load_pages(path)
    texts = [ocr_page(p) for p in pages]
    s.pages[file.name] = pages
    photo = next((x for x in map(extract_photo, pages) if x is not None), None)
    s.photos.pop(file.name, None)
    if photo:
        buffer = io.BytesIO()
        photo.save(buffer, format="PNG")
        s.photos[file.name] = buffer.getvalue()
    results = [extract(t) for t in texts]
    s.docs[file.name] = "\n".join(texts)
    return {"role": "assistant", "name": file.name, "results": results}


def show_photo(name, key):
    st.image(s.photos[name], caption=name, width=150)
    st.download_button("Download photo", s.photos[name],
                       f"{Path(name).stem}_photo.png", key=key)


def show(message, index):
    with st.chat_message(message["role"]):
        if "content" in message:
            st.markdown(message["content"])
            for name in message.get("photos", []):
                show_photo(name, f"a{index}{name}")
            return
        name = message["name"]
        st.markdown(f"#### {name}")
        if name in s.photos:
            show_photo(name, f"p{index}")
        for result in message["results"]:
            kind = str(result.get("document_type") or "Document").replace("_", " ").title()
            st.markdown(f"**{kind}**")
            for key, value in result.get("fields", {}).items():
                st.markdown(f"- {key.replace('_', ' ').title()}: {value or '—'}")
            if result.get("needs_review"):
                st.caption("Please check: " + ", ".join(result["needs_review"]))
        st.download_button("Download JSON", json.dumps(message["results"], indent=2),
                           f"{Path(name).stem}.json", key=f"j{index}")


with st.sidebar:
    st.title("📄 DocRAG")
    if st.button("＋ New chat", width="stretch"):
        s.messages, s.docs, s.photos, s.pages = [], {}, {}, {}
        for key in ("reply", "question", "preview", "jump"):
            s.pop(key, None)
        st.rerun()
    show_preview = st.toggle("Show preview", value=True)
    st.caption("🔒 Processed locally on this computer.")

# chat on the left, document preview on the right
if s.pages and show_preview:
    left, right = st.columns([1.2, 1], gap="medium")
    with right:
        if "jump" in s:
            s.preview = s.pop("jump")
        selected = st.selectbox("Preview", list(s.pages), key="preview")
        with st.container(height=600, border=True):
            for number, page in enumerate(s.pages[selected], 1):
                marked, count = highlight(page, s.get("reply", ""), s.get("question", ""))
                note = f" · {count} highlighted" if count else ""
                st.image(marked, caption=f"Page {number}{note}", width="stretch")
    chat = left.container(height=680, border=False)
else:
    chat = st.container()

with chat:
    if not s.messages:
        st.markdown("<h2 style='text-align:center;margin-top:20vh'>Which documents can I read?</h2>",
                    unsafe_allow_html=True)
    for i, message in enumerate(s.messages):
        show(message, i)

prompt = st.chat_input("Attach documents or ask a question",
                       accept_file="multiple", file_type=["pdf", "png", "jpg", "jpeg"])
if prompt:
    with chat:
        for number, file in enumerate(prompt.files, 1):
            s.messages.append({"role": "user", "content": f"📎 {file.name}"})
            with st.spinner(f"Reading {number} of {len(prompt.files)}: {file.name}"):
                try:
                    s.messages.append(process(file))
                except Exception as error:
                    s.messages.append({"role": "assistant",
                                       "content": f"Couldn't read {file.name}: {error}"})
        if prompt.text:
            s.messages.append({"role": "user", "content": prompt.text})
            if re.search(r"\b(photo|picture|pic)\b", prompt.text, re.IGNORECASE):
                text = "Here are the photos I found:" if s.photos else "I found no photo."
                s.messages.append({"role": "assistant", "content": text,
                                   "photos": list(s.photos)})
            else:
                with st.spinner("Thinking..."):
                    reply = answer(prompt.text, s.docs)
                s.messages.append({"role": "assistant", "content": reply})
                s.reply, s.question = reply, prompt.text
                for name, pages in s.pages.items():
                    if any(highlight(p, reply, prompt.text)[1] for p in pages):
                        s.jump = name
                        break
    st.rerun()