"""Collect proposals from isolated child processes.
Book: Chapter 11, section 11.4
Run: python lab.py demo
"""
import multiprocessing as mp
import os
from multiprocessing.connection import wait


# region: propose
def propose(card, channel):
    channel.send((card["role"], os.getpid(), card["candidate"]))
    channel.close()
# endregion


# region: collect
def collect(cards, parallel):
    ctx = mp.get_context("spawn")
    pending = []
    results = []
    def finish():
        while pending:
            reader = wait([reader for _, reader in pending])[0]
            process = next(p for p,r in pending if r is reader)
            pending.remove((process,reader))
            try:
                results.append(reader.recv())
            finally:
                reader.close()
                process.join()
        pending.clear()
    for card in cards:
        reader, writer = ctx.Pipe(False)
        process = ctx.Process(target=propose, args=(card, writer))
        process.start()
        writer.close()
        pending.append((process, reader))
        if not parallel:
            finish()
    finish()
    return results
# endregion
