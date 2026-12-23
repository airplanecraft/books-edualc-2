# Edualc — Memory, Tools, and Parallel Agents

**Chapter 12.6 field experiment.** [From delegation to a working board](DISPATCH.md)
includes the failed routing proposal, the review decisions and three measured runs.
Use the reader ZIP, main or tag `book-v2-ch14.6` for this addition.
The original `book-v2-ch14.4` exercises are unchanged.

Companion repository: https://github.com/airplanecraft/books-edualc-2
Code license: MIT. Python 3.12. Chapters 1–14.

Start in ch01/start with Python 3.12. Run `python lab.py check-start`, then
`python lab.py demo 1.2`. The demo runs a predefined scenario. No model
account or package installation is required. Read ch01/README.md before
editing. Treat imported parts as executable programs. Only import your own
trusted copies. A file digest detects changes but does not establish trust.

The baseline directory preserves the original code at commit
f8063674105b02995433092089c9320b1276aa26 on the taskflow branch of
airplanecraft/books-edualc (MIT). The search.py and
today.py shortcuts are copies of the originals under ch09 and ch14.
You do not need to install that edition or run its live examples.

The small model-and-tool loop was inspired by the design of mini-swe-agent.
The TaskFlow scenarios, approval state machine, exercises and tests here
are independent implementations. This teaching workspace is not a sandbox.


## One repository, fourteen labs

For the expanded English companion, use tag `book-v2-ch14.6`. Tags `book-v2-ch01` through
`book-v2-ch14` mark the original chapter checkpoints. Use the latest complete
checkout for the exercises so you have all fixes and the final recordings.

Keep this entire directory together. Each chNN/README.md describes its lab.
Use start for your edits and end for comparison. In chapters 1–12, after
implementing the specified functions, run the following from that start:

    python lab.py test all
    python lab.py save-part

The latest numbered revision of each module goes into the chapter 13 build.
The my-build directory is private to your checkout. Never import an unknown
revision. Chapters 7, 8 and the build acceptance lab use mcp==2.3.0. Keep
that development interpreter available. Git is required from chapter 9.
The runtime wheel builds from the bundled backend, without a package index.

The complete reference can be assembled in ch13/start with
`python lab.py select-build --reference` using the MCP environment.
It runs the reference qualification and prints a separate handoff directory.
Follow chapters 13 and 14 to qualify your own modules and transfer the result.

## Optional model exercise

From the repository root, `python model_lab.py history` reads a historical
DeepSeek call from the first volume. It does not send a request. The chapter 2
historical reply is from a separate recording. Local scripts and model test
doubles are distinct from these records. The optional live path requires
a local .env based on .env.example and separate payment authorization.
Inspect every request before consenting. Never run unreviewed generated code.
The two proposed edits are written as text only.

Run the companion suite in a fresh checkout with pytest and the MCP dependency:
`python -m pytest tests -q`. Tests check unfinished starter files as well as
reference implementations. Your edited copy should use its chapter-local tests.

## The recorded model experiment (12.5 and 13.3)

Run from this repository root with Python 3.12. No server is needed for replay.

    python compare.py first
    python compare.py replay

The two archives contain eight real Ollama calls to qwen3:4b (Q4_K_M, model
digest 359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7).
The first board edit left both columns empty. The second prompt asks for two
calls instead. Each round uses identical prompts across schedules. The
clock includes local generation and file capture, not acceptance. Server
queueing is possible. Local API fees were zero, excluding power and hardware.

Optional: with that local model already running on 127.0.0.1:11434, use
`python compare.py record-first` and `python compare.py record`. Each sends
four synthetic requests via gateway.py. Fresh responses stay under .edualc/.
Review them as data. Responses outside the narrow exercise syntax can fail
the comparison. Record mode never replaces the two shipped files. The install
check uses the shipped archives, rejects the first board draft, blocks its
stale request, then approves a replacement and its test separately. These
are scripted decisions, not new model calls or unattended execution of
arbitrary edits. The DeepSeek exercise in model_lab.py is separate.
