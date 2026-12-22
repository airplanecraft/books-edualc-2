"""Read a teaching sketch of three messages.
Book: Chapter 1, section 1.4
Run: python messages.py
"""
# region: messages
task = {"role": "user", "content": "Find the search condition."}
request = {"tool": "read", "path": "search.py"}
reply = {"role": "tool", "content": "Text read from search.py"}
# endregion

if __name__ == "__main__":
    for message in (task, request, reply):
        print(message)
