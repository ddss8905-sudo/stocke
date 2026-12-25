import { NextResponse } from "next/server";

// Only GitHub checks workflow permissions. Never dispatch with a server token from a public request.
export function POST() {
  return NextResponse.json(
    { error: "수동 실행은 GitHub Actions에서만 가능합니다. 페이지를 새로고침하세요." },
    { status: 403 },
  );
}
