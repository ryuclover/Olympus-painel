import { useState } from "react";
import { Building2, X } from "lucide-react";
import { testarBuscaCnpj } from "../api";

interface BuscaCnpjModalProps {
  onClose: () => void;
}

export function BuscaCnpjModal({ onClose }: BuscaCnpjModalProps) {
  const [cnpjInput, setCnpjInput] = useState("");
  const [cnaeInput, setCnaeInput] = useState("");
  const [ufInput, setUfInput] = useState("");
  const [feedback, setFeedback] = useState<string | null>(null);

  const handleTestar = async () => {
    try {
      const resData = await testarBuscaCnpj({
        cnpj: cnpjInput,
        cnae: cnaeInput,
        uf: ufInput,
      });
      setFeedback(resData.mensagem);
    } catch {
      setFeedback("Erro no envio da requisição de esqueleto CNPJ.");
    }
  };

  return (
    <div
      className="modal-overlay"
      style={{
        position: "fixed",
        inset: 0,
        background: "rgba(0,0,0,0.7)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        zIndex: 999,
        padding: "16px",
      }}
    >
      <div
        className="modal-content"
        style={{
          background: "#1e293b",
          padding: "24px",
          borderRadius: "12px",
          width: "100%",
          maxWidth: "480px",
          border: "1px solid var(--border-color)",
          color: "#fff",
          boxShadow: "0 20px 25px -5px rgba(0,0,0,0.5)",
        }}
      >
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            marginBottom: "16px",
          }}
        >
          <h3
            style={{
              margin: 0,
              display: "flex",
              alignItems: "center",
              gap: "8px",
              fontSize: "1.1rem",
            }}
          >
            <Building2 size={20} color="#3b82f6" /> Busca Avançada via CNPJ (Esqueleto)
          </h3>
          <button
            type="button"
            onClick={onClose}
            style={{
              background: "none",
              border: "none",
              color: "#94a3b8",
              cursor: "pointer",
              padding: "4px",
            }}
          >
            <X size={18} />
          </button>
        </div>

        <p
          style={{
            fontSize: "0.85rem",
            color: "#94a3b8",
            marginBottom: "16px",
            lineHeight: "1.4",
          }}
        >
          Estrutura base configurada para integração futura com APIs de consulta CNPJ
          (ReceitaWS, CNPJws, Sintegra).
        </p>

        <div
          style={{
            display: "flex",
            flexDirection: "column",
            gap: "12px",
            marginBottom: "20px",
          }}
        >
          <div>
            <label
              style={{
                fontSize: "0.8rem",
                fontWeight: 600,
                display: "block",
                marginBottom: "4px",
                color: "#cbd5e1",
              }}
            >
              CNPJ ou Razão Social
            </label>
            <input
              type="text"
              placeholder="Ex: 00.000.000/0001-91 ou Nome Fantasia"
              value={cnpjInput}
              onChange={(e) => setCnpjInput(e.target.value)}
              style={{
                width: "100%",
                padding: "10px 12px",
                borderRadius: "6px",
                border: "1px solid #334155",
                background: "#0f172a",
                color: "#fff",
                fontSize: "0.9rem",
              }}
            />
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "2fr 1fr", gap: "8px" }}>
            <div>
              <label
                style={{
                  fontSize: "0.8rem",
                  fontWeight: 600,
                  display: "block",
                  marginBottom: "4px",
                  color: "#cbd5e1",
                }}
              >
                CNAE (Nicho / Ramo)
              </label>
              <input
                type="text"
                placeholder="Ex: 4711-3/02"
                value={cnaeInput}
                onChange={(e) => setCnaeInput(e.target.value)}
                style={{
                  width: "100%",
                  padding: "10px 12px",
                  borderRadius: "6px",
                  border: "1px solid #334155",
                  background: "#0f172a",
                  color: "#fff",
                  fontSize: "0.9rem",
                }}
              />
            </div>
            <div>
              <label
                style={{
                  fontSize: "0.8rem",
                  fontWeight: 600,
                  display: "block",
                  marginBottom: "4px",
                  color: "#cbd5e1",
                }}
              >
                UF / Estado
              </label>
              <input
                type="text"
                placeholder="Ex: SP, BA"
                value={ufInput}
                onChange={(e) => setUfInput(e.target.value)}
                style={{
                  width: "100%",
                  padding: "10px 12px",
                  borderRadius: "6px",
                  border: "1px solid #334155",
                  background: "#0f172a",
                  color: "#fff",
                  fontSize: "0.9rem",
                }}
              />
            </div>
          </div>
        </div>

        {feedback && (
          <div
            style={{
              padding: "12px",
              background: "rgba(59,130,246,0.15)",
              border: "1px solid #3b82f6",
              color: "#60a5fa",
              borderRadius: "6px",
              fontSize: "0.85rem",
              marginBottom: "16px",
            }}
          >
            {feedback}
          </div>
        )}

        <div style={{ display: "flex", justifyContent: "flex-end", gap: "8px" }}>
          <button
            type="button"
            onClick={onClose}
            style={{
              padding: "8px 16px",
              borderRadius: "6px",
              border: "1px solid #334155",
              background: "transparent",
              color: "#cbd5e1",
              cursor: "pointer",
              fontSize: "0.85rem",
            }}
          >
            Fechar
          </button>
          <button
            type="button"
            onClick={handleTestar}
            style={{
              padding: "8px 16px",
              borderRadius: "6px",
              border: "none",
              background: "#3b82f6",
              color: "#fff",
              cursor: "pointer",
              fontWeight: 600,
              fontSize: "0.85rem",
            }}
          >
            Testar Requisição CNPJ
          </button>
        </div>
      </div>
    </div>
  );
}
