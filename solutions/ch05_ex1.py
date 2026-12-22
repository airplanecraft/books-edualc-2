"""Sort equal priorities using the declared tie breaker.
Book: Chapter 5, section 5.4
Run: python ch05_ex1.py
"""
tickets = [(1, "T9"), (1, "T2"), (2, "T1")]
for priority, key in sorted(tickets, key=lambda item: (item[0], int(item[1][1:]))):
    print(priority, key)
