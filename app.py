from flask import Flask, jsonify, render_template, request
from deep_translator import GoogleTranslator

app = Flask(__name__)
LANGUAGES = GoogleTranslator().get_supported_languages(as_dict=True)  # {name: code}
CODES = set(LANGUAGES.values())
MAX_CHARS = 5000


@app.route("/")
def home():
    return render_template("index.html", languages=LANGUAGES, max_chars=MAX_CHARS)


@app.route("/translate", methods=["POST"])
def translate():
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", "")).strip()
    source = data.get("source", "auto")
    target = data.get("target", "")

    if not text:
        return jsonify(error="Enter some text to translate."), 400
    if len(text) > MAX_CHARS:
        return jsonify(error=f"Keep the text under {MAX_CHARS} characters."), 400
    if target not in CODES or (source != "auto" and source not in CODES):
        return jsonify(error="Choose a language from the list."), 400

    try:
        result = GoogleTranslator(source=source, target=target).translate(text)
    except Exception:
        app.logger.exception("Translation failed")
        return jsonify(error="Translation failed. Check your internet connection and try again."), 502

    return jsonify(translation=result or "")


if __name__ == "__main__":
    app.run(debug=True)
