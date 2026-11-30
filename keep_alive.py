import logging
import os
from threading import Thread
from flask import Flask

logging.getLogger("werkzeug").setLevel(logging.ERROR)

app = Flask(__name__)


@app.route("/")
def home():
    return "Maysa bot aktif!", 200


def run():
    port = int(os.getenv("PORT", 10000))
    app.run(host="0.0.0.0", port=port, use_reloader=False)


def keep_alive():
    Thread(target=run, daemon=True).start()