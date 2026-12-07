import type { Metadata } from "next";
import localFont from "next/font/local";
import "./globals.css";

import { PageTransition } from "@/components/PageTransition";

import { Toaster } from "@/components/ui/Toaster";

const jakarta = localFont({
  src: "./fonts/plus-jakarta-sans-latin-wght-normal.woff2",
  weight: "200 800",
  variable: "--font-jakarta",
  display: "swap",
});

export const metadata: Metadata = {
  title: "VesteAí — Vista ideias. Venda looks.",
  description:
    "Crie cards de looks completos com IA, compartilhe e ganhe comissões por cada venda indicada.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="pt-BR" className={jakarta.variable}>
      <body className="font-sans">
        <PageTransition>{children}</PageTransition>
        {/* Fora do PageTransition: dentro dele o toast desmontaria a cada navegação,
            justo quando ele precisa sobreviver à troca de rota para dar a notícia. */}
        <Toaster />
      </body>
    </html>
  );
}
