"""Return matching task IDs.
Book: Chapter 4, section 4.1
Run: python lab.py test
"""
def search(tasks, query):
    matches = []
    for task in tasks:
        if task["status"] == "open" and query.lower() in task["title"].lower():
            matches.append(task["id"])
    return matches

# marker: amber-kite-47
