import type { Lead } from "../../shared/types/lead";
import type { BuscaStatus } from "./api";

export interface BuscaCacheState {
  categoria: string;
  localizacao: string;
  raio: number;
  buscaRapida: boolean;
  buscaSuperRapida: boolean;
  ignorarFixos: boolean;
  buscaCompleta: boolean;
  leads: Lead[];
  totalLeads: number;
  status: BuscaStatus | null;
  buscaTimestamp: string | null;
  simulatedGlobal: number;
  simulatedLocal: number;
}

export const buscaStore: BuscaCacheState = {
  categoria: "",
  localizacao: "",
  raio: 20,
  buscaRapida: true,
  buscaSuperRapida: false,
  ignorarFixos: true,
  buscaCompleta: false,
  leads: [],
  totalLeads: 0,
  status: null,
  buscaTimestamp: null,
  simulatedGlobal: 0,
  simulatedLocal: 0,
};
