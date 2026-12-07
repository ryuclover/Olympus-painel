export type LeadStatus = "novo" | "quente" | "morno" | "frio" | "contatado" | "qualificado" | "fechado";
export type KanbanStage = "novo" | "qualificado" | "contatado" | "interessado" | "fechado";

export interface Lead {
  id: string;
  empresa: string;
  categoria: string;
  avaliacao: number;
  totalAvaliacoes: number;
  telefone: string;
  score: number;
  status: LeadStatus;
  etapa: KanbanStage;
  endereco: string;
  cidade: string;
  estado: string;
  site?: string;
  email?: string;
  enriquecimento: {
    instagram: boolean;
    email: boolean;
    site: boolean;
    whatsappBusiness: boolean;
    horarioFuncionamento?: string;
  };
  avaliacaoDistribuicao: { estrelas: number; quantidade: number }[];
  tags: string[];
  observacao?: string;
  valorFechado?: number;
  lat: number;
  lng: number;
  fotoUrl?: string;
  tipoTelefone?: string;
  temWhatsapp?: boolean;
  whatsappLink?: string;
  urlMaps?: string;
}
