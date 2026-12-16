import sys


def stop():
    try:
        sys.exit(7)
    finally:
        print("cleanup")


try:
    stop()
except Exception:
    print("wrong handler")
except SystemExit as e:
    print(e.args)

try:
    sys.exit("stopped")
except BaseException as e:
    print(e)

try:
    sys.exit()
except SystemExit as e:
    print(e.args)

try:
    sys.exit(None)
except SystemExit as e:
    print(e.args)

raise SystemExit(None)
