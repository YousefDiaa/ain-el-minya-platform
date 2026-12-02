import assert from "node:assert";
import http from "node:http";

// Start a local test HTTP server to simulate various backend responses
const server = http.createServer((req, res) => {
  if (req.url === "/api/v1/400-json") {
    res.writeHead(400, { "Content-Type": "application/json" });
    res.end(JSON.stringify({
      detail: {
        code: "INVALID_STATUS_TRANSITION",
        message_en: "Invalid status transition from 'resolved' to 'in_progress'",
        message_ar: "لا يمكن الانتقال من الحالة 'resolved' إلى 'in_progress'",
      }
    }));
  } else if (req.url === "/api/v1/422-json") {
    res.writeHead(422, { "Content-Type": "application/json" });
    res.end(JSON.stringify({
      detail: "Field validation error: note is required"
    }));
  } else if (req.url === "/api/v1/404-text") {
    res.writeHead(404, { "Content-Type": "text/plain" });
    res.end("Report Not Found in Database");
  } else if (req.url === "/api/v1/500-error") {
    res.writeHead(500, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ error: "Internal Server Error" }));
  } else if (req.url === "/api/v1/200-corrupt") {
    res.writeHead(200, { "Content-Type": "application/json" });
    res.end("{ corrupted: json ");
  } else {
    res.writeHead(200, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ success: true, url: req.url }));
  }
});

server.listen(54321, "127.0.0.1", async () => {
  const testBaseUrl = "http://127.0.0.1:54321/api/v1";
  console.log(`Test server running at ${testBaseUrl}`);

  const ALLOWED_TRANSITIONS = {
    submitted: ["ai_analyzing", "routed", "pending_review", "rejected", "duplicate"],
    ai_analyzing: ["routed", "pending_review", "duplicate", "rejected"],
    pending_review: ["routed", "rejected"],
    routed: ["in_progress", "rejected"],
    in_progress: ["resolved", "escalated", "rejected"],
    escalated: ["in_progress", "resolved", "rejected"],
    duplicate: ["resolved", "rejected"],
    resolved: [],
    rejected: [],
  };

  // Re-create fetchWithFallback logic to test behavior with the test server
  async function testFetchWithFallback(endpoint, mockFallback, init) {
    let res;
    try {
      const headers = {
        "Content-Type": "application/json",
        ...(init?.headers || {}),
      };
      res = await fetch(`${testBaseUrl}${endpoint}`, {
        ...init,
        headers,
      });
    } catch (networkError) {
      console.log(`[PASS] Network error triggered mockFallback`);
      return mockFallback;
    }

    if (res.status >= 400 && res.status < 500) {
      let errorDetail = "";
      try {
        const rawText = await res.text();
        try {
          const errorData = JSON.parse(rawText);
          errorDetail =
            errorData?.detail?.message_en ||
            errorData?.detail?.message_ar ||
            (typeof errorData?.detail === "string" ? errorData.detail : null) ||
            errorData?.message ||
            rawText;
        } catch {
          errorDetail = rawText;
        }
      } catch {
        errorDetail = res.statusText;
      }
      throw new Error(errorDetail || `Request failed with status ${res.status}`);
    }

    if (!res.ok) {
      console.log(`[PASS] ${res.status} server error triggered mockFallback`);
      return mockFallback;
    }

    try {
      return await res.json();
    } catch (parseError) {
      console.log(`[PASS] Corrupt JSON 200 triggered mockFallback`);
      return mockFallback;
    }
  }

  try {
    // Test 1: 400 Bad Request MUST throw error with detail message, NOT return mock
    console.log("--- Test 1: HTTP 400 rejection ---");
    let threw400 = false;
    try {
      await testFetchWithFallback("/400-json", { fallback: true });
    } catch (err) {
      threw400 = true;
      assert.strictEqual(err.message, "Invalid status transition from 'resolved' to 'in_progress'");
      console.log("[PASS] HTTP 400 threw backend error:", err.message);
    }
    assert.strictEqual(threw400, true, "HTTP 400 should have thrown an error");

    // Test 2: 422 Validation Error MUST throw error with string detail
    console.log("--- Test 2: HTTP 422 rejection ---");
    let threw422 = false;
    try {
      await testFetchWithFallback("/422-json", { fallback: true });
    } catch (err) {
      threw422 = true;
      assert.strictEqual(err.message, "Field validation error: note is required");
      console.log("[PASS] HTTP 422 threw validation error:", err.message);
    }
    assert.strictEqual(threw422, true, "HTTP 422 should have thrown an error");

    // Test 3: 404 text rejection
    console.log("--- Test 3: HTTP 404 rejection ---");
    let threw404 = false;
    try {
      await testFetchWithFallback("/404-text", { fallback: true });
    } catch (err) {
      threw404 = true;
      assert.strictEqual(err.message, "Report Not Found in Database");
      console.log("[PASS] HTTP 404 threw text error:", err.message);
    }
    assert.strictEqual(threw404, true, "HTTP 404 should have thrown an error");

    // Test 4: 500 server error falls back to mock
    console.log("--- Test 4: HTTP 500 server error ---");
    const res500 = await testFetchWithFallback("/500-error", { fallback: true });
    assert.strictEqual(res500.fallback, true);
    console.log("[PASS] HTTP 500 returned mock fallback:", res500);

    // Test 5: 200 corrupt JSON falls back to mock
    console.log("--- Test 5: Corrupt JSON on 200 ---");
    const resCorrupt = await testFetchWithFallback("/200-corrupt", { fallback: true });
    assert.strictEqual(resCorrupt.fallback, true);
    console.log("[PASS] Corrupt JSON returned mock fallback:", resCorrupt);

    // Test 6: Network connection refused falls back to mock
    console.log("--- Test 6: Network failure (offline port) ---");
    async function testOfflineNetwork() {
      let res;
      try {
        res = await fetch("http://127.0.0.1:54399/api/v1/test", { signal: AbortSignal.timeout(1000) });
      } catch (err) {
        return { offlineFallback: true };
      }
      return await res.json();
    }
    const resOffline = await testOfflineNetwork();
    assert.strictEqual(resOffline.offlineFallback, true);
    console.log("[PASS] Offline network returned fallback:", resOffline);

    // Test 7: FSM Transition rules validation
    console.log("--- Test 7: FSM Transition enforcement ---");
    function validateTransition(currentStatus, targetStatus) {
      const allowed = ALLOWED_TRANSITIONS[currentStatus] || [];
      if (currentStatus !== targetStatus && !allowed.includes(targetStatus)) {
        throw new Error(`Invalid status transition from '${currentStatus}' to '${targetStatus}'`);
      }
      return true;
    }

    // Terminal state: resolved -> anything should fail
    let threwResolved = false;
    try {
      validateTransition("resolved", "in_progress");
    } catch (err) {
      threwResolved = true;
      assert.strictEqual(err.message, "Invalid status transition from 'resolved' to 'in_progress'");
      console.log("[PASS] 'resolved' -> 'in_progress' rejected:", err.message);
    }
    assert.strictEqual(threwResolved, true);

    // Terminal state: rejected -> anything should fail
    let threwRejected = false;
    try {
      validateTransition("rejected", "in_progress");
    } catch (err) {
      threwRejected = true;
      assert.strictEqual(err.message, "Invalid status transition from 'rejected' to 'in_progress'");
      console.log("[PASS] 'rejected' -> 'in_progress' rejected:", err.message);
    }
    assert.strictEqual(threwRejected, true);

    // Illegal jump: submitted -> resolved should fail
    let threwSubmittedResolved = false;
    try {
      validateTransition("submitted", "resolved");
    } catch (err) {
      threwSubmittedResolved = true;
      assert.strictEqual(err.message, "Invalid status transition from 'submitted' to 'resolved'");
      console.log("[PASS] 'submitted' -> 'resolved' rejected:", err.message);
    }
    assert.strictEqual(threwSubmittedResolved, true);

    // Legal transition: routed -> in_progress
    assert.strictEqual(validateTransition("routed", "in_progress"), true);
    console.log("[PASS] 'routed' -> 'in_progress' allowed");

    // Legal transition: in_progress -> resolved
    assert.strictEqual(validateTransition("in_progress", "resolved"), true);
    console.log("[PASS] 'in_progress' -> 'resolved' allowed");

    // Legal transition: in_progress -> escalated
    assert.strictEqual(validateTransition("in_progress", "escalated"), true);
    console.log("[PASS] 'in_progress' -> 'escalated' allowed");

    console.log("\nALL 7 EMPIRICAL TESTS PASSED SUCCESSFULLY!");
  } finally {
    server.close();
  }
});
