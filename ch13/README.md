# Build and hand off Edualc

Use your chapter 7 Python environment and enter start. Run the following commands in order.

```console
python lab.py check-start
python lab.py assemble --mine
python lab.py build --mine
python lab.py install-check --mine
python lab.py acceptance --mine
python lab.py select-build --mine
python lab.py init-repo --integrated
python lab.py export
```

In the printed handoff directory, verify the release, install it and run the delivery check.

```console
python lab.py verify-release
python lab.py install
python lab.py handoff-check --target delivered
python lab.py handoff-check --target delivered --profile alternate
```

Give the recipient lab.py, release/, delivered/ and delivery.json. Repeat the last four commands in a fresh directory.

## Book listings

Paths start at the repository root.

| Source file | Listing | Region |
|---|---|---|
| `kit/assembly.py` | 13.1 | `collect` |
| `kit/install.py` | 13.2 | `verify` |
