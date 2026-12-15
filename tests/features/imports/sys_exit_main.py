# sys.exit(main()) (main returns no value, so the exit code is 0)
import sys


def main():
    print("run")


if __name__ == "__main__":
    sys.exit(main())
