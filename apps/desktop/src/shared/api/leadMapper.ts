import type { Lead } from "../types/lead";

export interface ApiLead {
  place_id: string;
  nome: string;
  categoria: string;
  avaliacao?: number;
  total_avaliacoes?: number;
  telefone?: string;
  endereco?: string;
  cidade?: string;
  estado?: string;
  site?: string;
  site_status?: string;
  lat?: number;
  lng?: number;
  score?: number;
  status?: string;
  tags?: string;
  valor_fechado?: number;
  foto_url?: string;
  tipo_telefone?: string;
  tem_whatsapp?: number | boolean;
  observacoes?: string;
  observacao?: string;
  whatsapp_link?: string;
  url_maps?: string;
  instagram_url?: string;
}

export function apiLeadToLead(a: ApiLead): Lead {
  const temWpp = Boolean(a.tem_whatsapp);
  const telefone = a.telefone ?? "";
  return {
    id: a.place_id,
    empresa: a.nome,
    categoria: a.categoria ?? "",
    avaliacao: a.avaliacao ?? 0,
    totalAvaliacoes: a.total_avaliacoes ?? 0,
    telefone,
    score: a.score ?? 0,
    status: (a.status as Lead["status"]) ?? "novo",
    etapa: "novo",
    endereco: a.endereco ?? "",
    cidade: a.cidade ?? "",
    estado: a.estado ?? "",
    site: a.site || undefined,
    valorFechado: a.valor_fechado ?? 0,
    enriquecimento: {
      instagram: Boolean(a.instagram_url),
      email: false,
      site: Boolean(a.site && a.site_status === "ok"),
      whatsappBusiness: temWpp,
    },
    avaliacaoDistribuicao: [5, 4, 3, 2, 1].map((estrelas) => ({ estrelas, quantidade: 0 })),
    tags: a.tags ? a.tags.split(",").filter(Boolean) : [],
    lat: a.lat ?? 0,
    lng: a.lng ?? 0,
    fotoUrl: a.foto_url,
    tipoTelefone: a.tipo_telefone,
    temWhatsapp: temWpp,
    whatsappLink:
      a.whatsapp_link ||
      (temWpp && telefone ? `https://wa.me/55${telefone.replace(/\D/g, "")}` : undefined),
    urlMaps: a.url_maps,
    observacao: a.observacoes || a.observacao,
  };
}
