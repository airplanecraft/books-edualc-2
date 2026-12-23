# Chapter 12.6 lab · Who pays for a second draft?

In the short experiment in the book, the clock stops when two replies arrive. Imagine that you are the person who needs to ship the board. You still need to check the drafts, merge them and show a colleague that the API board really is the API board. How long did that take?

Use the expanded companion from the reader ZIP or the repository's main branch. The original book-v2-ch14.4 tag contains the chapter exercises. This additional experiment runs alongside them. Open a terminal in the companion root. You need Python 3.12 and Git. The following command runs without a model account or a network connection.

```sh
python dispatch.py replay
```

The script builds three new practice repositories. Each starts with two empty views and the same wrong route. It checks each recorded request against the exercise, validates each proposed syntax tree before using the code, creates two local commits, merges them and opens the generated HTML with a parser. It repeats the check after the repair. The seconds printed are **the original elapsed times**. Your local replay will take a different amount of time.

## Predict one failure

Open `dispatch-runs/auto/auto-delegate.json` and find `request.messages[0].content`. The rows contain ID, status, priority and prerequisite. The two T8 rows belong to different projects. Look at the six tickets in the Web and API projects, including the completed ticket. The CLI lists ready tickets. The board also explains what is waiting. Cover the last two columns and work out the rows yourself.

| Project | CLI and Ready | Waiting |
|---|---|---|
| Web | T5 | T8 waits for T5 |
| API | T8, T9 | T10 waits for T9 |
| Docs | empty | empty |

Suppose both functions pass. The router still calls the board with Web for every project. Which of the three projects would hide this defect? Check the before field in dispatch-runs/auto/result.json. Compare that with the call in auto-route.json and the after field. The host checks the rows against fixed expectations in ch12/end/lab.py. The model supplies the view code and the routing expression.

## Follow a request

1. Open rejected-plan.json. Our first attempt stopped because the planner put its tool under response. That failed call is outside the timing table. We added a JSON schema to all three runs.
2. Open dispatch-runs/auto/auto-plan.json. The model can ask to read the tickets or delegate immediately. If it reads, the host supplies the ticket rows in the next request. When the planner requests read_tasks, the driver takes the strategy from the subsequent delegate response. Inspect the strategy and reason in auto-delegate.json. These are structured actions interpreted by this driver. No cloud tool API is involved.
3. Compare auto-board0.json with auto-board1.json. The host deliberately declines the first board draft, even if the code is right. Find the earlier answer inside the next request. A new request needs a fresh decision. The example uses an automated review policy with a fixed accepted syntax tree. A model's suggested test never authorizes a change.
4. In result.json, match board0 and board1 to the two proposals. The digest covers the proposed source. Both drafts have the same digest but different decisions. The route decision rejects the first call. The route-write digest covers the corrected expression from retry. The route-test digest covers the complete repaired main.py. Write and test decisions are separate. The experiment creates new disposable working trees during replay. It grants no permissions in your project. Git identifiers for new commits can differ. The replay checks the base commit and final file tree.

## Why we kept the bad runs

Open failed-draft/auto-board2.json. Even the third attempt offered the filename in place of the file contents. We removed the extra evidence field and described the source field explicitly. In failed-route/auto-route.json the model changed double quotes to single quotes around Web. The board would still show the wrong tickets. In failed-schema/auto-retry.json the driver itself requested a source field and then looked for a call field. We corrected the driver.

In the measured runs, the routing retry **supplies the exact target expression** after a bad call. Compare the route and retry requests. This measures a guided repair. The code also spells out the expected view expressions and can provide a full template on a third attempt. Count the proposals that actually needed that template. These controls make an offline result checkable. They tell you little about how this model would design a new feature unaided.

## Measure the whole run

The local gateway used Ollama and qwen3:4b (Q4_K_M, model digest 359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7). It sent fixed synthetic data with thinking off, temperature zero, seed 17 and an output cap of 350 tokens per request. There are at most ten requests per run. The host lets the model choose between reading and delegating, and between serial and parallel drafts. Only the last choice is overridden in the two controlled runs. The gateway sends no private workspace data. All three runs used a warm local service. They ran in the order shown.

| Run | Draft schedule | Requests | Input tokens | Output tokens | Start to clean commit |
|---|---|---:|---:|---:|---:|
| Planner choice | serial | 7 | 1,157 | 189 | 20.080 s |
| Forced serial | serial | 7 | 1,157 | 189 | 21.622 s |
| Forced parallel | parallel | 7 | 1,157 | 189 | 21.342 s |

To check the second row, open dispatch-runs/serial/result.json. Subtract start_ns from end_ns and divide by a billion. The interval includes setup, planning, both drafts, review, retries, tests, merge and the final repair commit. Automated decisions mean zero human waiting time. The two initial worker requests overlapped by 3.277 seconds in the parallel run, measured at the client. That doesn't establish simultaneous GPU execution. The end-to-end difference was just 0.280 seconds. Even the two serial runs differed by more than that. One pair gives no reliable speed forecast.

Use each request ID once within a run. The planner and delegate calls used 219 input and 57 output tokens together. The first two worker proposals used 410 and 69. The second board used 275 and 36. The routing proposal and correction used 253 and 27. You can check those sums against usage in the individual files. Input uses `response.prompt_eval_count`. The raw `response.prompt_eval_cached_count` totals are 895, 895 and 821 in table order. Do not add them to input. Cache state varied between runs and may affect the timing. Local API charges were USD 0. Electricity and hardware costs are unknown.

The four failed development attempts sit outside the table. In order, rejected-plan.json used 66/151 input/output tokens, failed-route used 1,230/782, failed-draft used 1,173/164 and failed-schema used 1,157/277. Request names restart in each directory. Include the directory in the key when comparing attempts.

## Optional fresh run

With Ollama already serving qwen3:4b at 127.0.0.1:11434, run `python dispatch.py record`. This starts local inference immediately and writes a new temporary directory. It never overwrites the published recordings. A different model build can produce a different proposal or hit a limit. Inspect the last saved response before retrying. For a quick transfer exercise, predict which checks would fail if the router always chose API instead of Web.
