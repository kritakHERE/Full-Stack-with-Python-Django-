# userName = input("Enter your username: ")
# print("Hello, " + userName + "! Welcome to the cult! (^v^) ")

# age = int(input("Enter your age: "))

# print(f"Hello, {userName}! next year you will be {age + 1} years old! GGs")

fruit = ["apple", "banana", "cherry"]
print(fruit)
print(fruit[0], fruit[-1])
print(fruit[0:2]) # form index a, take b items if fruit[a:b], eg, a = 0, b = 2
print(len(fruit))
print("banana" in fruit)

fruit.append("pineapple")
print(fruit)

fruit.insert(1, "date")
print(fruit)

fruit.extend(["guava", "cherry"])
print(fruit)

last = fruit.pop()
print(fruit,"\nLast item from above item that is poped and taken out into last variable: \n"+ last)

fruit.remove("guava")
print(fruit)

del fruit[3]
print(fruit)

print(fruit.index("banana"))

