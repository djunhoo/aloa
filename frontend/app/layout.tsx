import "./globals.css";

export const metadata = {
  title: "aloa — 로스트아크 AI 챗봇",
  description: "ai + 로아 · RAG + 로스트아크 Open API 툴콜 챗봇",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ko">
      <body>{children}</body>
    </html>
  );
}
