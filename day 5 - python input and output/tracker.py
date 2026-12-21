player_name = input("Enter player name: ")
starting_score = int(input("Enter the starting score: "))

print(f"Hello {player_name}! your score in next round will be {starting_score + 10}")

scores = [45, 80, 12, 60]
scores.append(starting_score)
scores.insert(1, 99)
scores.extend([30, 50])

scores.remove(12)
last_score = scores.pop()
del scores[0]

if 80 in scores:
    print(scores.index(80))

print(min(scores), max(scores), sum(scores), len(scores))
print(sorted(scores, reverse=True))

tags = ["fast", "pro", "ai", "streak"]
tags.append("gg")
tags.sort(key=len)
print(tags)
