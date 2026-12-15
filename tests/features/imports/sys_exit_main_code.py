# sys.exit(main()) (main's return value becomes the exit code)
import sys


def main():
    print("run")
    return 3


if __name__ == "__main__":
    sys.exit(main())
