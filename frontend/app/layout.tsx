import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "OneClick AI",
  description: "Record once. Automate again."
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
