# Install the assistant

Run `python lab.py check-start` with Python 3.12. Create separate build-env and run-env virtual environments. Use the build interpreter to install the requirements from wheelhouse and build the wheel with isolation disabled. Install that wheel in run-env and run `python lab.py export-install` from this directory. Keep the wheel and both paths printed by the exporter.

Copy demo outside the source tree. Start the installed edualc command there and examine the proposed report before approving it. Review the checks separately before approving their execution.
