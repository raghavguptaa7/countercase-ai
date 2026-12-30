import test from "node:test";
import assert from "node:assert/strict";
import { appendHistory, loadHistory, saveHistory, LIMIT } from "./history.mjs";
const request = { problem: "maximum", language: "java", code: "return 1;" };
const result = { failed: false, tested: 200 };
test("history retains newest submissions and caps storage", () => {
  let rows = [];
  for (let i = 0; i < 50; i++) rows = appendHistory(rows, request, result, i);
  assert.equal(rows.length, LIMIT);
  assert.equal(rows[0].at, 49);
  assert.equal(rows.at(-1).at, 20);
});
test("persistence, invalid data, and clearing", () => {
  let data;
  const storage = {
    getItem: () => data,
    setItem: (_, value) => (data = value),
    removeItem: () => (data = undefined),
  };
  const rows = appendHistory([], request, result, 42);
  assert.ok(saveHistory(storage, rows));
  assert.deepEqual(loadHistory(storage), rows);
  saveHistory(storage, []);
  assert.deepEqual(loadHistory(storage), []);
  data = "broken";
  assert.deepEqual(loadHistory(storage), []);
});
test("blocked storage is nonfatal", () => {
  const blocked = {
    getItem() {
      throw Error();
    },
    setItem() {
      throw Error();
    },
  };
  assert.deepEqual(loadHistory(blocked), []);
  assert.equal(saveHistory(blocked, [1]), false);
});
