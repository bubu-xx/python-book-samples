with open("members.txt", "w", encoding="cp932") as f:
    f.write("会員番号①　ささき\n")

with open("members.txt", encoding="utf-8") as f:
    print(f.read())
