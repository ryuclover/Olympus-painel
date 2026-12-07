import type { BuscaStatus } from "../api";

interface BuscaProgressBannerProps {
  status: BuscaStatus;
  simulatedProgressGlobal: number;
  simulatedProgressLocal: number;
}

export function BuscaProgressBanner({
  status,
  simulatedProgressGlobal,
  simulatedProgressLocal,
}: BuscaProgressBannerProps) {
  return (
    <div className="progress-box">
      <p className="progress-msg">{status.mensagem}</p>

      {status.progresso_global !== undefined && (
        <div style={{ marginBottom: "12px" }}>
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              fontSize: "0.75rem",
              marginBottom: "4px",
            }}
          >
            <span>Progresso Geral</span>
            <span>{Math.round(simulatedProgressGlobal)}%</span>
          </div>
          <div
            className="progress-track"
            style={{
              height: "8px",
              backgroundColor: "var(--bg-card)",
              border: "1px solid var(--border-color)",
              overflow: "hidden",
            }}
          >
            <div
              className="progress-fill shimmer-effect"
              style={{
                width: `${simulatedProgressGlobal}%`,
                backgroundColor: "var(--accent-blue)",
              }}
            />
          </div>
        </div>
      )}

      {status.total > 0 && (
        <div>
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              fontSize: "0.7rem",
              opacity: 0.8,
              marginBottom: "2px",
            }}
          >
            <span>Etapa Atual</span>
            <span>{Math.round(simulatedProgressLocal)}%</span>
          </div>
          <div
            className="progress-track"
            style={{
              height: "4px",
              backgroundColor: "var(--bg-card)",
              overflow: "hidden",
            }}
          >
            <div
              className="progress-fill shimmer-effect"
              style={{
                width: `${simulatedProgressLocal}%`,
                backgroundColor: "var(--accent-color)",
              }}
            />
          </div>
        </div>
      )}
    </div>
  );
}
