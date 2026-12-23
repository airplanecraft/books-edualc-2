# Read local team rules over MCP

Use Python 3.12 in start. Create an environment with python -m venv env, activate it and install requirements.txt with python -m pip install -r requirements.txt. Run python lab.py check-start and python lab.py probe rules. Implement resolve and validate in client.py. Run python lab.py /mcp list and python lab.py /mcp team:rules API. The offline suite runs with python lab.py test all and uses only the standard library. The end directory contains the completed implementation.

## Book listings

Paths start at the repository root.

| Source file | Listing | Region |
|---|---|---|
| `ch07/end/server.py` | 7.1 | `rules` |
| `ch07/end/bridge.py` | 7.2 | `request` |
| `ch07/end/client.py` | 7.3 | `resolve` |
| `ch07/end/client.py` | 7.4 | `validate` |
| `ch07/end/lab.py` | 7.5 | `text` |
