import type { Metadata } from "next";
import "./globals.css";
import { Toaster } from "react-hot-toast";  // 👈 ADD THIS

export const metadata: Metadata = {
  title: "Loan Origination System",
  description: "Frontend for the Loan Origination backend workflow",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="bg-slate-50 text-slate-900">
        {children}

        {/* 👇 ADD THIS */}
        <Toaster
          position="top-right"
          toastOptions={{
            style: {
              background: "#0f172a",
              color: "#fff",
            },
          }}
        />
      </body>
    </html>
  );
}