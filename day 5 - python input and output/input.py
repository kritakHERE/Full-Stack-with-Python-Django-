# userName = input("Enter your username: ")
# print("Hello, " + userName + "! Welcome to the cult! (^v^) ")

# age = int(input("Enter your age: "))

# print(f"Hello, {userName}! next year you will be {age + 1} years old! GGs")

# fruit = ["apple", "banana", "cherry"]
# print(fruit)
# print(fruit[0], fruit[-1])
# print(fruit[0:2]) # form index a, take b items if fruit[a:b], eg, a = 0, b = 2
# print(len(fruit))
# print("banana" in fruit)

# fruit.append("pineapple")
# print(fruit)

# fruit.insert(1, "date")
# print(fruit)

# fruit.extend(["guava", "cherry"])
# print(fruit)

# last = fruit.pop()
# print(fruit,"\nLast item from above item that is poped and taken out into last variable: \n"+ last)

# fruit.remove("guava")
# print(fruit)

# del fruit[3]
# print(fruit)

# print(fruit.index("banana"))


# nums = [9,8,1,3,4,2,6,7,0,5]

# print(sorted(nums, reverse=True))

# print("min ", min(nums), " max " , max(nums), " sum ", sum(nums), " Len ", len(nums))

# words = ["fun", "is", "python"]
# words.append("programming")
# print(words)
# words.sort(key=len)
# print(words)

# dictionaries

# person = {"name": "Ashma Aryal", "age":30, "city": "New York"}
# print(person.get("name"))

# person["email"] = "ashma@gmail.com"
# person["number"] = "9872783777"
# print(person.get("email"))
# print(len(person))

# print(person.items())


#setsssssssssssssssss
# nums = {1,2,2,3,3,3,3,3}
# print(nums)
# print(set([1,2,2,3,3,3,3,3]))

# empty = set()
# print(empty)

# nums.add(10)
# nums.remove(3)
# print(nums)
# nums.discard(2)
# print(nums)

#bitwise

# print(5 & 3, 5 | 3, 5 ^ 3, 5<< 1, 5>>1)

# a = {1,2,3,4}
# b = {3,4,5,6}
# print(a | b) # union
# print(a & b) # intersection
# print(a - b) # 
# print(a ^ b)
# print({1,2}<=a)
print({n*n for n in range(5)})
