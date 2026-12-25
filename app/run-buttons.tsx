import { ExternalLink, RefreshCw } from "lucide-react";
import type { Market, Strategy, Timeframe } from "@/lib/types";

const workflows = { NASDAQ: "nasdaq", KOSDAQ: "kosdaq", KOSPI_API: "kospi-api" };

export function RunButtons({ market, strategy, timeframe, date }: { market: Market; strategy: Strategy; timeframe: Timeframe; date?: string }) {
  const gap = strategy === "gap224";
  const workflow = gap ? "gap224" : workflows[market];
  return (
    <div className="runPanel">
      <a className="primaryButton" href={`https://github.com/ddss8905-sudo/stocke/actions/workflows/${workflow}.yml`} target="_blank" rel="noopener noreferrer">
        <ExternalLink size={16} /> GitHub에서 {market} 검사 실행
      </a>
      <a className="secondaryButton" href={`/?market=${market}&strategy=${strategy}&timeframe=${timeframe}${date ? `&date=${encodeURIComponent(date)}` : ""}`}>
        <RefreshCw size={16} /> 결과 새로고침
      </a>
      <p className="runMessage">
        GitHub에 실행 권한이 있는 계정으로 로그인한 뒤 Run workflow를 선택하세요.
        {gap && <> Market은 {market}, Operation은 오늘 검사 시 scan, 기준 데이터 준비 시 prepare를 선택하세요.</>}
      </p>
    </div>
  );
}
