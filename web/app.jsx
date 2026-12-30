import React, { useState as state, useEffect, useRef } from "react";
import { appendHistory, loadHistory, saveHistory } from "./history.mjs";
import { createRoot } from "react-dom/client";
import {
  Braces,
  RotateCcw,
  Play,
  Copy,
  ArrowRight,
  Check,
  FlaskConical,
  Shuffle,
  AlertCircle,
  Sparkles,
  History,
  ChevronDown,
} from "lucide-react";

async function api(route, body) {
  const r = await fetch(
    "/api/" + route,
    body
      ? {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        }
      : {},
  );
  const x = await r.json();
  if (!r.ok)
    throw Error(
      typeof x.detail === "string"
        ? x.detail
        : "Use 1–24 integers, a valid target and a seed between 0 and 999999.",
    );
  return x;
}
const fmt = (a) => "[" + a.join(", ") + "]";
function Trace({ trace, code }) {
  const [step, seek] = state(0);
  const [line, name, value] = trace[step];
  const values = new Map(
    trace.slice(0, step + 1).map(([, key, v]) => [key, v]),
  );
  return (
    <details>
      <summary>
        Execution trace · {trace.length} assignments
        {trace.length === 120 ? " (limit reached)" : ""}
      </summary>
      <div className="actions">
        <button disabled={!step} onClick={() => seek(step - 1)}>
          Previous
        </button>
        <small>
          {step + 1} / {trace.length}
        </small>
        <button
          disabled={step === trace.length - 1}
          onClick={() => seek(step + 1)}
        >
          Next
        </button>
      </div>
      <input
        className="scrub"
        aria-label="Trace step"
        type="range"
        min={0}
        max={trace.length - 1}
        value={step}
        onChange={(e) => seek(+e.target.value)}
      />
      <code>
        L{line} · {code.split("\n")[line - 1]?.trim()}
      </code>
      <div className="cells">
        {Array.from(values, ([key, v]) => (
          <div key={key} className={name === key ? "lit" : ""}>
            {key} = {v}
          </div>
        ))}
      </div>
      <details>
        <summary>All assignments</summary>
        {trace.map(([ln, v, x], i) => (
          <code key={i}>
            L{ln} {v} = {x}
          </code>
        ))}
      </details>
    </details>
  );
}
function Workbench({ data }) {
  const [key, select] = state("shortest"),
    p = data.items[key];
  const [language, switchLanguage] = state("java"),
    slot = key + ":" + language,
    starter = p.templates[language];
  const [drafts, edit] = state({}),
    code = drafts[slot] ?? starter;
  const [seed, setSeed] = state(3),
    [custom, manual] = state(false),
    [arr, setArr] = state(fmt(p.sample[0])),
    [k, target] = state(p.sample[1]);
  const [out, result] = state(null),
    [error, fail] = state(""),
    [busy, loading] = state(false),
    [hint, tell] = state(""),
    [copied, copy] = state(false);
  const [history, setHistory] = state(() => loadHistory(window.localStorage));
  const [saved, setSaved] = state(true);
  const restoring = useRef(false);
  const [profile, setProfile] = state(null);
  useEffect(() => {
    setSaved(saveHistory(window.localStorage, history));
  }, [history]);
  const request = () => ({
    problem: key,
    language,
    code,
    seed: +seed,
    ...(custom ? { a: JSON.parse(arr), k: +k } : {}),
  });
  const reset = () => {
    result(null);
    setProfile(null);
    fail("");
    tell("");
    copy(false);
  };
  async function run(record = true) {
    reset();
    loading(true);
    try {
      const submitted = request();
      const response = await api("check", submitted);
      result(response);
      if (record)
        setHistory((rows) => appendHistory(rows, submitted, response));
    } catch (e) {
      fail(
        e instanceof SyntaxError ? "Enter an array like [-5, 6]." : e.message,
      );
    } finally {
      loading(false);
    }
  }
  useEffect(() => {
    if (restoring.current) {
      restoring.current = false;
      return;
    }
    run(false);
  }, [key, language]);
  function restore(row) {
    const r = row.request;
    if (!data.items[r.problem]) return;
    restoring.current = key !== r.problem || language !== r.language;
    reset();
    select(r.problem);
    switchLanguage(r.language);
    edit((d) => ({ ...d, [r.problem + ":" + r.language]: r.code }));
    setSeed(r.seed);
    manual(Array.isArray(r.a));
    setArr(fmt(r.a ?? data.items[r.problem].sample[0]));
    target(r.k ?? data.items[r.problem].sample[1]);
    result(row.result);
  }
  function input(a, t) {
    reset();
    manual(true);
    setArr(fmt(a));
    target(t);
  }
  async function benchmark() {
    loading(true);
    try {
      const response = await api("profile", {
        problem: key,
        language,
        code,
        seed: +seed,
      });
      setProfile(response);
    } catch (e) {
      setProfile({ error: e.message });
    } finally {
      loading(false);
    }
  }
  async function explain(mode) {
    loading(true);
    try {
      tell((await api("explain", { ...request(), mode })).hint);
    } catch (e) {
      tell(e.message);
    } finally {
      loading(false);
    }
  }
  return (
    <>
      <header>
        <div>
          <b className="logo">
            <Braces size={24} />
          </b>
          <strong>
            CounterCase <em>AI</em>
          </strong>
          <span className="sep" />
          Workbench
          <small>
            <i /> Local engine
          </small>
        </div>
      </header>
      <main>
        <div className="intro">
          <div>
            <label>ALGORITHM LAB</label>
            <h1>
              Find the breaking case<span>.</span>
            </h1>
          </div>
          <div className="choose">
            <FlaskConical size={17} />
            <select
              aria-label="Challenge"
              disabled={busy}
              value={key}
              onChange={(e) => {
                let v = e.target.value;
                reset();
                select(v);
                manual(false);
                setArr(fmt(data.items[v].sample[0]));
                target(data.items[v].sample[1]);
              }}
            >
              {Object.entries(data.items).map(([v, p]) => (
                <option key={v} value={v}>
                  {p.name}
                </option>
              ))}
            </select>
            <ChevronDown size={15} />
          </div>
        </div>
        <div className="grid">
          <section>
            <div className="bar">
              <b>Solution</b>
              <select
                aria-label="Language"
                className="pill"
                disabled={busy}
                value={language}
                onChange={(e) => {
                  reset();
                  switchLanguage(e.target.value);
                }}
              >
                <option value="java">Java ▾</option>
                <option value="cpp">C++ ▾</option>
                <option value="python">Python ▾</option>
              </select>
              <button
                disabled={busy}
                title="Reset code"
                aria-label="Reset code"
                onClick={() => {
                  edit({ ...drafts, [slot]: starter });
                  reset();
                }}
              >
                <RotateCcw size={15} />
              </button>
            </div>
            <div className="spec">
              <strong>{p.tag}</strong> {p.spec}
            </div>
            <div className="editor">
              <pre aria-hidden="true">
                {code
                  .split("\n")
                  .map((_, i) => i + 1)
                  .join("\n")}
              </pre>
              <textarea
                aria-label="Solution"
                spellCheck="false"
                wrap="off"
                disabled={busy}
                value={code}
                onChange={(e) => {
                  edit({ ...drafts, [slot]: e.target.value });
                  reset();
                }}
                onScroll={(e) =>
                  (e.target.previousSibling.scrollTop = e.target.scrollTop)
                }
                onKeyDown={(e) => {
                  if (e.key === "Tab") {
                    e.preventDefault();
                    let t = e.target,
                      pos = t.selectionStart;
                    edit({
                      ...drafts,
                      [slot]:
                        code.slice(0, pos) +
                        "    " +
                        code.slice(t.selectionEnd),
                    });
                    reset();
                    requestAnimationFrame(() =>
                      t.setSelectionRange(pos + 4, pos + 4),
                    );
                  }
                }}
              />
            </div>
            <fieldset disabled={busy}>
              <div className="tabs">
                {["Generated", "Custom input"].map((s, i) => (
                  <button
                    key={s}
                    className={custom === !!i ? "selected" : ""}
                    onClick={() => {
                      manual(!!i);
                      reset();
                    }}
                  >
                    {s}
                  </button>
                ))}
              </div>
              {custom ? (
                <div className="config">
                  <input
                    aria-label="Array"
                    value={arr}
                    onChange={(e) => {
                      setArr(e.target.value);
                      reset();
                    }}
                  />
                  {!["alternating", "profit", "maximum", "rising"].includes(key) && (
                    <>
                      k
                      <input
                        aria-label="Target"
                        type="number"
                        value={k}
                        onChange={(e) => {
                          target(e.target.value);
                          reset();
                        }}
                      />
                    </>
                  )}
                </div>
              ) : (
                <div className="config">
                  Seed
                  <input
                    aria-label="Seed"
                    type="number"
                    value={seed}
                    onChange={(e) => {
                      setSeed(e.target.value);
                      reset();
                    }}
                  />
                  <button
                    aria-label="Random seed"
                    onClick={() => {
                      setSeed(Math.floor(Math.random() * 999999));
                      reset();
                    }}
                  >
                    <Shuffle size={15} />
                  </button>
                  <small>Up to 200 cases</small>
                </div>
              )}
              <button className="run" onClick={() => run()}>
                <Play size={16} fill="currentColor" />
                {busy
                  ? "Working…"
                  : custom
                    ? "Test input"
                    : "Find counterexample"}
              </button>
            </fieldset>
          </section>
          <section aria-live="polite">
            <div className="bar">
              <b>Test results</b>
              {out && (
                <small>
                  {out.tested} {out.tested === 1 ? "case" : "cases"} tested
                </small>
              )}
            </div>
            {!out ? (
              <div className="pad">
                {error || "Run your solution to inspect the result."}
              </div>
            ) : !out.failed ? (
              <div className="pad">
                <h2>
                  <Check /> Checks passed
                </h2>
                No mismatch in these cases. Try another seed or input.
              </div>
            ) : (
              <>
                <div className="pad">
                  <div className="status">
                    <AlertCircle size={19} /> Wrong answer
                  </div>
                  <div className="sub">
                    INPUT REDUCTION{" "}
                    <small>
                      {out.original.length} <ArrowRight size={13} />{" "}
                      {out.a.length} values
                    </small>
                  </div>
                  <code>{fmt(out.original)}</code>
                  <div className="cells">
                    {out.a.map((x, i) => (
                      <div
                        key={i}
                        className={
                          i >= out.witness[0] && i <= out.witness[1]
                            ? "lit"
                            : ""
                        }
                      >
                        {x}
                      </div>
                    ))}
                    {!["alternating", "profit", "maximum", "rising"].includes(key) && (
                      <span>k = {out.k}</span>
                    )}
                  </div>
                  <div className="answers">
                    <div>
                      Expected<b>{out.want}</b>
                    </div>
                    <div>
                      Returned<b>{out.got}</b>
                    </div>
                  </div>
                  <div className="actions">
                    <button disabled={busy} onClick={() => input(out.a, out.k)}>
                      <History size={15} />
                      Use reduced input
                    </button>
                    <button
                      onClick={async () => {
                        try {
                          await navigator.clipboard.writeText(
                            JSON.stringify({ a: out.a, k: out.k }),
                          );
                          copy(true);
                        } catch {
                          tell(
                            "Clipboard unavailable. Use reduced input to select the values.",
                          );
                        }
                      }}
                    >
                      {copied ? <Check size={15} /> : <Copy size={15} />}{" "}
                      {copied ? "Copied" : "Copy"}
                    </button>
                  </div>
                </div>
                <article>
                  <b>Why it fails</b>
                  <p>{out.note}</p>
                  {data.ai ? (
                    <>
                      <small>Send code and trace to OpenAI</small>
                      <div className="actions">
                        {["hint", "walkthrough"].map((mode) => (
                          <button
                            key={mode}
                            disabled={busy}
                            onClick={() => explain(mode)}
                          >
                            <Sparkles size={15} />
                            {mode === "hint" ? "Get a hint" : "Walk through"}
                          </button>
                        ))}
                      </div>
                    </>
                  ) : (
                    <small>Local analysis · AI hints optional</small>
                  )}
                  {hint && <p>{hint}</p>}
                </article>
                {out.trace.length > 0 && (
                  <Trace trace={out.trace} code={code} />
                )}
              </>
            )}
          </section>
        </div>
        <section className="history-panel">
          <div className="bar">
            <b>Performance analytics</b>
            <button disabled={busy} onClick={benchmark}>
              Measure steps
            </button>
          </div>
          <div className="pad">
            <p>
              Seeded samples at four array sizes. Counts measure interpreter
              work and exclude errored runs from step summaries.
            </p>
            {profile?.error ? (
              <p>{profile.error}</p>
            ) : profile ? (
              <>
                <div
                  className="profile-table"
                  role="region"
                  aria-label="Performance results"
                  tabIndex={0}
                >
                  <table>
                    <thead>
                      <tr>
                        <th>Size</th>
                        <th>Median steps</th>
                        <th>Max steps</th>
                        <th>Passed</th>
                        <th>Wrong</th>
                        <th>Errors</th>
                      </tr>
                    </thead>
                    <tbody>
                      {profile.rows.map((row) => (
                        <tr key={row.size}>
                          <td>{row.size}</td>
                          <td>
                            {row.median_steps ?? "—"}
                            <div className="meter">
                              <span
                                style={{
                                  width:
                                    ((row.median_steps ?? 0) /
                                      Math.max(
                                        1,
                                        ...profile.rows.map(
                                          (r) => r.median_steps ?? 0,
                                        ),
                                      )) *
                                      100 +
                                    "%",
                                }}
                              />
                            </div>
                          </td>
                          <td>{row.max_steps ?? "—"}</td>
                          <td>
                            {row.passed}/{profile.samples}
                          </td>
                          <td>{row.wrong}</td>
                          <td>{row.errors}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <small>
                  Compare the same language and seed. These measurements do not
                  prove asymptotic complexity.
                </small>
              </>
            ) : (
              <small>
                Measure steps to compare how work grows with input size.
              </small>
            )}
          </div>
        </section>
        <section className="history-panel">
          <div className="bar">
            <b>Submission history</b>
            <small>{history.length} saved</small>
            <button
              disabled={busy || !history.length}
              onClick={() => setHistory([])}
            >
              Clear
            </button>
          </div>
          <div className="pad">
            <p>
              Explicit runs are saved in this browser, including code and
              inputs.{" "}
              {saved
                ? "Up to 30 submissions."
                : "Storage unavailable; history lasts until reload."}
            </p>
            {history.length === 0 ? (
              <small>No submissions yet. Run a solution to save it.</small>
            ) : (
              <div className="history-list">
                {history.map((row) => (
                  <div key={row.id} className="history-row">
                    <div>
                      <b>
                        {data.items[row.request.problem]?.name ??
                          row.request.problem}
                      </b>
                      <small>
                        {row.request.language.toUpperCase()} ·{" "}
                        {new Date(row.at).toLocaleString()}
                      </small>
                    </div>
                    <span
                      className={
                        row.result.failed ? "history-fail" : "history-pass"
                      }
                    >
                      {row.result.failed ? "Wrong answer" : "Passed"}
                    </span>
                    <button
                      disabled={busy || !data.items[row.request.problem]}
                      onClick={() => restore(row)}
                    >
                      Restore
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        </section>
        <details>
          <summary>Editor guide</summary>Write a function body in the selected
          language subset using read-only array a and target k. Use integers,
          scalar assignments, indexing, min, max, if/else, while, for and
          return. Use a.length in Java, a.size() in C++ or len(a) in Python.
          Declare one initialized integer at a time in Java and C++. All
          variables share one scope. No imports, functions, list construction or
          external access. The highlighted cells mark a valid reference answer.
          Reduction removes individual elements until no single deletion
          preserves a wrong answer.
        </details>
      </main>
    </>
  );
}
const root = createRoot(document.getElementById("root"));
api("problems")
  .then((data) => root.render(<Workbench data={data} />))
  .catch(() => root.render(<p>Start the API server and reload.</p>));
