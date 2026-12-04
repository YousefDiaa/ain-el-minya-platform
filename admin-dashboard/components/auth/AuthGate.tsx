"use client";

import { useEffect, useState } from "react";

// Same hosted-API resolution as the rest of the dashboard, so the login form does
// not fall back to localhost on the deployed site.
import { API_BASE_URL as API } from "@/lib/api";

export function AuthGate({ children }: { children: React.ReactNode }) {
  const [ready, setReady] = useState(false);
  const [authed, setAuthed] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    setAuthed(!!localStorage.getItem("access_token"));
    setReady(true);
    const onUnauth = () => setAuthed(false);
    window.addEventListener("auth:unauthorized", onUnauth);
    return () => window.removeEventListener("auth:unauthorized", onUnauth);
  }, []);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const res = await fetch(`${API}/auth/admin/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: email.trim().toLowerCase(),
          password,
        }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        throw new Error(
          data?.detail?.message_ar ||
            (typeof data?.detail === "string" ? data.detail : "") ||
            "تعذر تسجيل الدخول"
        );
      }
      localStorage.setItem("access_token", data.access_token);
      if (data.refresh_token)
        localStorage.setItem("refresh_token", data.refresh_token);
      setAuthed(true);
      window.location.reload();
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
          تسجيل دخول المسؤولين بالبريد الإلكتروني وكلمة المرور
        </p>

        <input
          dir="ltr"
          type="email"
          autoComplete="username"
          required
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="admin@elminya.gov.eg"
          className="w-full rounded-xl bg-black/5 px-4 py-3 text-center outline-none focus:ring-2 focus:ring-primary"
        />

        <div className="relative">
          <input
            dir="ltr"
            type={showPassword ? "text" : "password"}
            autoComplete="current-password"
            required
            minLength={8}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="كلمة المرور"
            className="w-full rounded-xl bg-black/5 px-4 py-3 pe-12 text-center outline-none focus:ring-2 focus:ring-primary"
          />
          <button
            type="button"
            onClick={() => setShowPassword((v) => !v)}
            className="absolute inset-y-0 end-2 my-auto h-8 rounded-lg px-2 text-xs font-semibold text-muted-foreground hover:text-foreground"
            aria-label={showPassword ? "إخفاء كلمة المرور" : "إظهار كلمة المرور"}
          >
            {showPassword ? "إخفاء" : "إظهار"}
          </button>
        </div>

        {error && <p className="text-sm text-red-600">{error}</p>}

        <button
          disabled={busy}
          className="w-full rounded-xl bg-primary text-white py-3 font-semibold disabled:opacity-60"
        >
          {busy ? "..." : "دخول"}
        </button>

        <p className="text-[11px] text-muted-foreground">
          الدخول مخصص لحسابات المسؤولين فقط. المواطنون يستخدمون تطبيق الهاتف.
        </p>
      </form>
    </div>
  );
}
