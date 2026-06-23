import os

from app import app

if __name__ == "__main__":
    app.run(debug=os.environ.get("UMBOOK_DEBUG") == "1")
