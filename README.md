# CounterCase AI

Find an input that breaks your algorithm, watch its variables change, and replay a smaller failure after fixing it.

![CounterCase reducing a ten-element input to two values](docs/workbench.png)

## Try it locally

Run with Docker from the project root.

```sh
docker build -t countercase .
docker run --rm -p 127.0.0.1:8000:8000 countercase
```

For a resource-limited local deployment, run `docker compose up --build`. Compose binds only to localhost, uses a read-only filesystem and includes a health probe.

Or use Python 3.12 and Node 22. Run in a virtual environment.

```sh
python -m pip install -r requirements.txt
npm ci
npm run build
python -m unittest discover -s tests -v
python -m uvicorn app:app
```

Open [the workbench](http://localhost:8000) or [interactive API docs](http://localhost:8000/docs). No database or model account required.

## Choose a challenge

The editor opens in Java. Switch between Java, C++ and Python to keep separate drafts for each challenge until you reload the page.

| Challenge | What to investigate |
| --- | --- |
| Shortest subarray | Negative values in sliding windows |
| Maximum subarray | Empty versus nonempty ranges |
| Longest exact sum | Repeated prefix sums |
| Longest increasing run | Equal adjacent values |
| First occurrence | Left boundaries with duplicates |
| Last occurrence | Right boundaries with duplicates |
| Maximum trading gain | Running minimum initialization |
| Count threshold matches | Equality at a boundary |
| Longest alternating parity run | Resetting state after a tie |

## Reproduce the first bug

1. Open Shortest subarray with seed 3. Case 12 fails. The reducer drops eight values while preserving the wrong answer.
2. Click **Use reduced input**. For `[-5, 6]` with target 2, the total reaches only 1. The window never shrinks, so the algorithm misses the valid length-one subarray `[6]`.
3. Expand **Execution trace** and step through the changes to `total`. Try this Java fix and click **Test input**.

```java
int best = a.length + 1;
for (int i = 0; i < a.length; i++) {
    int total = 0;
    for (int j = i; j < a.length; j++) {
        total += a[j];
        if (total >= k) best = Math.min(best, j - i + 1);
    }
}
if (best > a.length) return -1;
return best;
```

For the Python equivalent, switch the language selector to Python.

```python
best = len(a) + 1
for i in range(len(a)):
    total = 0
    for j in range(i, len(a)):
        total += a[j]
        if total >= k:
            best = min(best, j - i + 1)
return best if best <= len(a) else -1
```

4. Switch back to Generated and rerun. Try Maximum subarray and First occurrence next.

## Submission history and performance

Click **Find counterexample** or **Test input** to save a completed submission. The latest 30 results, source bodies and request inputs are stored in this browser. Restore reloads the original result and source. Clear deletes local history. Automatic previews and AI requests are excluded.

Click **Measure steps** to run 12 generated arrays at each of four sizes (4, 8, 16, 24). The table reports median and maximum interpreter step counts for completed runs, plus passes, wrong answers and errors. Compare the same seed and language. These counts are interpreter operations and cannot establish native execution speed or a formal time-complexity bound.

## Design and limits

React → FastAPI → bounded integer interpreter → independent reference solver → single-element deletion reducer → replay trace.

- A seeded run stops at the first mismatch or runtime error. Passing a finite test set does not prove correctness.
- The reducer preserves wrong answers and holds the target fixed. It finds a case where no individual deletion works, without guaranteeing a global minimum.
- Enter a function body with read-only array `a` and target `k`. Python uses its AST parser. Tree-sitter parses Java and C++ into the same restricted instruction set. No submitted code is compiled or run natively.
- Use one initialized scalar per declaration, indexing, arithmetic, comparisons, conditionals, loops and integer returns. Use `a.length`, `a.size()` or `len(a)` respectively for Java, C++ and Python. Java and C++ division truncates toward zero. The interpreter uses one scope and bounded integers, without native type checking, overflow behavior or unsigned conversions.
- Each run has a 12,000-step budget per input. The trace retains the first 120 assignments.
- Local explanations for the nine built-in challenges are written by hand. With a server-side OPENAI_API_KEY, requesting a hint or walkthrough sends your code, the problem statement, verified failure and up to 24 initial assignments to the OpenAI Responses API. API charges may apply. OPENAI_MODEL overrides the default model. Never paste secrets into a solution.
- This is a local development tool. Public deployments need request limits, authentication and resource isolation. No user accounts or server-side submission storage. The Docker Compose setup is intended for local or trusted use; do not expose the API to the public without authentication and request limits.

## Browser smoke test

With the built application running locally, install Playwright in the development environment and run:

```sh
python -m pip install playwright
python -m playwright install chromium
python scripts/browser_smoke.py
```

Set COUNTERCASE_URL to test a different server, or CHROMIUM_PATH to use an existing Chromium executable. The smoke test uses an isolated browser context.
