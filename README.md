# CounterCase AI

Find an input that breaks your algorithm, watch its variables change, and replay a smaller failure after fixing it.

![CounterCase reducing a ten-element input to two values](docs/workbench.png)

## Try it locally

Run with Docker from the project root.

```sh
docker build -t countercase .
docker run --rm -p 127.0.0.1:8000:8000 countercase
```

Or use Python 3.12 and Node 22. Run in a virtual environment.

```sh
python -m pip install -r requirements.txt
npm ci
npm run build
python -m unittest discover -s tests -v
python -m uvicorn app:app
```

Open [the workbench](http://localhost:8000) or [interactive API docs](http://localhost:8000/docs). No database or model account required.

## Reproduce the first bug

1. Open Shortest subarray with seed 3. Case 12 fails. The reducer drops eight values while preserving the wrong answer.
2. Click **Use reduced input**. For `[-5, 6]` with target 2, the total reaches only 1. The window never shrinks, so the algorithm misses the valid length-one subarray `[6]`.
3. Expand **Execution trace** to see the running total. Replace the editor contents with this reference solution and retest.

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

## Design and limits

React → FastAPI → bounded Python subset interpreter → independent reference solver → single-element deletion reducer → replay trace.

- A seeded run stops at the first mismatch or runtime error. Passing a finite test set does not prove correctness.
- The reducer preserves wrong answers and holds the target fixed. It finds a case where no individual deletion works, without guaranteeing a global minimum.
- The editor accepts an integer-only Python function body. See Editor guide in the UI. Loops have a step budget. The trace retains the first 120 assignments.
- Local explanations for the three built-in examples are written by hand. With a server-side OPENAI_API_KEY, a separate opt-in button sends your code, the problem statement and verified failure to the OpenAI Responses API. API charges may apply. OPENAI_MODEL overrides the default model. Never paste secrets into a solution.
- This is a local development tool. Public deployments need request limits, authentication and resource isolation. No user accounts or persistent submissions in this version.
