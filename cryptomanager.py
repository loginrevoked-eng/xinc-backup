class CryptoManager:
    def __init__(self):
        pass

    @staticmethod
    def get_key():
        return b"1234567890123456"


if __name__ == "__main__":
    crypto_manager = CryptoManager()
    print(crypto_manager.get_key())
