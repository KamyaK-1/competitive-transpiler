# Nested functions returning no value, keyword arguments, and defaults
def report(items):
    lines = []

    def emit(label, value=0, suffix="!"):
        lines.append(f"{label}={value}{suffix}")

    for i, it in enumerate(items):
        emit(it, i)
    emit("end")
    emit(suffix="?", label="kw", value=99)
    return lines


print(report(["a", "b"]))
