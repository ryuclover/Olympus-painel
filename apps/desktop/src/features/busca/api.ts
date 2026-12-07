import { apiGet, apiPost } from "../../shared/api/httpClient";
import type { ApiLead } from "../../shared/api/leadMapper";

export interface BuscaStatus {
  rodando: boolean;
  progresso_global?: number;
  progresso: number;
  total: number;
  mensagem: string;
  erro: string | null;
}

export interface IniciarBuscaPayload {
  categoria: string;
  localizacao: string;
  raio_km: number;
  busca_rapida: boolean;
  busca_super_rapida: boolean;
  ignorar_fixos: boolean;
  busca_completa: boolean;
}

export function buscarLeadsSalvos(desde?: string) {
  const params = new URLSearchParams({ limit: "500" });
  if (desde) params.set("desde", desde);
  return apiGet<{ leads?: ApiLead[]; total?: number }>(`/api/leads?${params}`);
}

export function obterStatusBusca() {
  return apiGet<BuscaStatus>("/api/buscar/status");
}

export function iniciarBusca(payload: IniciarBuscaPayload) {
  return apiPost<{ ok: boolean; localizacao_resolvida?: string; erro?: string }>(
    "/api/buscar",
    payload
  );
}

export function pararBusca() {
  return apiPost<{ ok: boolean; mensagem?: string }>("/api/buscar/parar");
}

export function testarBuscaCnpj(payload: { cnpj: string; cnae: string; uf: string }) {
  return apiPost<{ status: string; mensagem: string }>("/api/buscar/cnpj", payload);
}
