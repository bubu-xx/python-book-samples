import sys

if len(sys.argv) < 2:
    print("使い方： python greet.py 名前")
else:
    name = sys.argv[1]
    print(f"こんにちは、{name}さん")
