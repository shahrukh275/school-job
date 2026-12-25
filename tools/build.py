import importlib
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "content"))

from bookkit import Book  # noqa: E402


def main():
    mod_name, out = sys.argv[1], sys.argv[2]
    mod = importlib.import_module(mod_name)
    meta = dict(mod.META)
    book = Book(meta)
    book.chapters = meta["chapters"]
    book.build(out)


if __name__ == "__main__":
    main()
