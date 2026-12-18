"""`python -m mugs_web`: serve on HOST:PORT (defaults 127.0.0.1:8000), one worker."""

import os

import uvicorn


def main():
    uvicorn.run("mugs_web.app:app", host=os.environ.get("HOST", "127.0.0.1"),
                port=int(os.environ.get("PORT", "8000")), workers=1, access_log=True)


if __name__ == "__main__":
    main()
