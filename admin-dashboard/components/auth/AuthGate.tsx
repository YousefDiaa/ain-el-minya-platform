"use client";

import { useEffect, useState } from "react";

const API =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

export function AuthGate({ children }: { children: React.ReactNode }) {
  const [ready, setReady] = useState(false);
  const [authed, setAuthed] = useState(false);
  const [phone, setPhone] = useState("");
  const [code, setCode] = useState("");
  const [step, setStep] = useState<"phone" | "code">("phone");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    setAuthed(!!localStorage.getItem("access_token"));
    setReady(true);
    const onUnauth = () => setAuthed(false);
    window.addEventListener("auth:unauthorized", onUnauth);
    return () => window.removeEventListener("auth:unauthorized", onUnauth);
  }, []);

  async function post(path: string, body: object) {
    const res = await fetch(`${API}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(
        data?.detail?.message_ar ||
          (typeof data?.detail === "string" ? data.detail : "") ||
          "تعذر تنفيذ الطلب"
      );
    }
    return data;
  }

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      if (step === "phone") {
        await post("/auth/request-otp", { phone: phone.trim() });
        setStep("code");
      } else {
        const data = await post("/auth/verify-otp", {
          phone: phone.trim(),
          code: code.trim(),
        });
        localStorage.setItem("access_token", data.access_token);
        if (data.refresh_token)
          localStorage.setItem("refresh_token", data.refresh_token);
        setAuthed(true);
        window.location.reload();
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "حدث خطأ");
    } finally {
      setBusy(false);
    }
  }

  if (!ready) return null;
  if (authed) return <>{children}</>;

  return (
    <div className="min-h-screen w-full flex items-center justify-center p-6">
      <form
        onSubmit={submit}
        className="ios-card w-full max-w-sm p-8 space-y-5 text-center"
      >
        <img src="/logo.svg" alt="" width={64} height={64} className="mx-auto" />
        <h1 className="text-xl font-bold">عين المنيا</h1>
        <p className="text-sm text-muted-foreground">
          {step === "phone"
            ? "سجّل الدخول برقم هاتف المسؤول"
            : "أدخل رمز التحقق المرسل إليك"}
        </p>
        {step === "phone" ? (
          <input
            dir="ltr"
            inputMode="tel"
            required
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            placeholder="01XXXXXXXXX"
            className="w-full rounded-xl bg-black/5 px-4 py-3 text-center outline-none focus:ring-2 focus:ring-primary"
          />
        ) : (
          <input
            dir="ltr"
            inputMode="numeric"
            required
            maxLength={6}
            value={code}
            onChange={(e) => setCode(e.target.value)}
            placeholder="______"
            className="w-full rounded-xl bg-black/5 px-4 py-3 text-center tracking-widest outline-none focus:ring-2 focus:ring-primary"
          />
        )}
        {error && <p className="text-sm text-red-600">{error}</p>}
        <button
          disabled={busy}
          className="w-full rounded-xl bg-primary text-white py-3 font-semibold disabled:opacity-60"
        >
          {busy ? "..." : step === "phone" ? "إرسال الرمز" : "دخول"}
        </button>
      </form>
    </div>
  );
}
