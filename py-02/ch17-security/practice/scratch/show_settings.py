"""設定を読んで、表示してみる。"""

from stockrep.settings import load_settings

settings = load_settings()
print(settings)
print(settings.api_token)
