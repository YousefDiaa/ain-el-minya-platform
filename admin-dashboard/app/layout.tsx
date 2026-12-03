import type { Metadata } from "next";
import "./globals.css";
import { LanguageProvider } from "@/components/providers/LanguageProvider";
import { ThemeProvider } from "@/components/providers/ThemeProvider";
import { AuthGate } from "@/components/auth/AuthGate";
import { Sidebar } from "@/components/layout/sidebar";
import { MobileNav } from "@/components/layout/mobile-nav";

export const metadata: Metadata = {
  title: "عين المنيا - لوحة تحكم الإدارة والعمليات البلدية",
  description:
    "منظومة إدارة البلاغات البلدية والتحقق الذكي بالذكاء الاصطناعي - محافظة المنيا",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="ar" dir="rtl" suppressHydrationWarning>
      <body className="min-h-screen bg-background text-foreground antialiased selection:bg-primary/20 selection:text-primary">
        <ThemeProvider>
        <LanguageProvider>
          <AuthGate>
          <div className="flex min-h-screen">
            <Sidebar />
            <MobileNav />
            <div className="flex-1 flex flex-col min-w-0">
              <main className="flex-1 p-4 sm:p-6 md:p-8 pb-24 lg:pb-8 space-y-4 sm:space-y-6 overflow-y-auto">
                {children}
              </main>
            </div>
          </div>
          </AuthGate>
        </LanguageProvider>
        </ThemeProvider>
      </body>
    </html>
  );
}
