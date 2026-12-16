try:
    raise SystemExit(-3)
except Exception:
    print("wrong handler")
finally:
    print("cleanup")
