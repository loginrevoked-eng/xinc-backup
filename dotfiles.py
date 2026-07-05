import io, os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

MAGIC = b"ERDIUM1"
MAX_SIZE = 10 * 1024 * 1024


def _encrypt(key: bytes, data: bytes) -> bytes:
    iv = os.urandom(16)
    pad = 16 - len(data) % 16
    padded = data + bytes([pad] * pad)
    ct = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).encryptor()
    return iv + ct.update(padded) + ct.finalize()


def _decrypt(key: bytes, data: bytes) -> bytes:
    iv, ct = data[:16], data[16:]
    dec = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor()
    padded = dec.update(ct) + dec.finalize()
    return padded[:-padded[-1]]


class SecureFile(io.BytesIO):
    """BytesIO + AES-CBC encryption. Writes to disk on close/flush."""

    def __init__(self, path: str, mode: str = "r", key: bytes = None):
        if key is not None and len(key) not in (16, 24, 32):
            raise ValueError("key must be 16, 24, or 32 bytes")

        self.path = path
        self.mode = mode
        self.key  = key
        self._text = "b" not in mode

        data = b""
        if "w" not in mode and os.path.exists(path):
            raw = open(path, "rb").read()
            if os.path.getsize(path) > MAX_SIZE:
                raise OSError(f"{path!r} too large")
            if key:
                if not raw.startswith(MAGIC):
                    raise ValueError(f"{path!r} missing magic header")
                data = _decrypt(key, raw[len(MAGIC):])
            else:
                data = raw

        super().__init__(data)

        if "a" in mode:
            self.seek(0, io.SEEK_END)

    # --- text mode shims ---

    def read(self, size=-1):
        data = super().read(size)
        return data.decode() if self._text else data

    def readline(self, size=-1):
        data = super().readline(size)
        return data.decode() if self._text else data

    def write(self, data):
        if isinstance(data, str):
            data = data.encode()
        return super().write(data)

    # --- persistence ---

    def flush(self):
        if "w" not in self.mode and "a" not in self.mode and "+" not in self.mode:
            return
        data = self.getvalue()
        if self.key:
            open(self.path, "wb").write(MAGIC + _encrypt(self.key, data))
        else:
            open(self.path, "wb").write(data)

    def close(self):
        if not self.closed:
            self.flush()
        super().close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()


def secure_open(path, mode="r", *, key=None):
    return SecureFile(path, mode, key)


if __name__ == "__main__":
    KEY  = b"1234567890123456"
    PATH = "test.dat"

    with secure_open(PATH, "w", key=KEY) as f:
        f.write("Hello\nWorld\n")

    with secure_open(PATH, "a", key=KEY) as f:
        f.write("Appended\n")

    with secure_open(PATH, "r", key=KEY) as f:
        for line in f.readlines():
            print(repr(line))

    print("done.")
