import os

reader, writer = os.pipe()
payload = b"A\x00\nB\r\n\x1aC"
print(os.write(writer, payload))
os.close(writer)
print(os.read(reader, 16), os.read(reader, 1))
os.close(reader)

path = "portable_descriptors.txt"
with open(path, "w") as out:
    print("one", file=out)
    out.write("two\n")
with open(path) as src:
    print(repr(src.readline()), repr(src.read()))
print(os.path.exists(path), os.path.getsize(path))
os.remove(path)
print(os.path.exists(path))
