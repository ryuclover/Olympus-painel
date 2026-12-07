import { useState, useEffect, useRef, useCallback, useMemo } from "react";
import {
  Search, SlidersHorizontal, Download, ChevronDown,
  MapPin, Loader2, AlertCircle, CheckCircle2, Grid, Map as MapIcon,
  X, Filter, Check, Send, Building2, ArrowRight, Globe
} from "lucide-react";
import { LeadRow } from "../leads/components/LeadRow";
import { LeadDetailPanel } from "../leads/components/LeadDetailPanel";
import { LeadMap } from "../leads/components/LeadMap";
import { KanbanBoard } from "../leads/components/KanbanBoard";
import { ModalEnvioMassa } from "../leads/components/ModalEnvioMassa";
import type { Lead } from "../../shared/types/lead";
import { apiLeadToLead } from "../../shared/api/leadMapper";
import {
  buscarLeadsSalvos,
  iniciarBusca,
  obterStatusBusca,
  pararBusca,
  type BuscaStatus,
} from "./api";
import { buscaStore } from "./buscaState";
import { BuscaProgressBanner } from "./components/BuscaProgressBanner";
import { BuscaCnpjModal } from "./components/BuscaCnpjModal";

const CATEGORIAS_SUGERIDAS = [
  "Todos os Comércios (Geral)",
  "Restaurante", "Pizzaria", "Hamburgueria", "Padaria", "Cafeteria",
  "Clinica medica", "Odontologia", "Fisioterapia", "Psicologia", "Estetica",
  "Academia", "Farmacia", "Pet shop", "Veterinaria",
  "Mecanica", "Eletricista", "Advocacia", "Contabilidade", "Imobiliaria",
  "Loja de Roupas", "Salao de Beleza", "Barbearia", "Supermercado"
];

export function BuscarLeads() {
  const [categoria, setCategoria] = useState(buscaStore.categoria);
  const [localizacao, setLocalizacao] = useState(buscaStore.localizacao);
  const [raio, setRaio] = useState(buscaStore.raio);
  const [buscaRapida, setBuscaRapida] = useState(buscaStore.buscaRapida);
  const [buscaSuperRapida, setBuscaSuperRapida] = useState(buscaStore.buscaSuperRapida);
  const [ignorarFixos, setIgnorarFixos] = useState(buscaStore.ignorarFixos);
  const [showSugestoes, setShowSugestoes] = useState(false);

  const [leads, setLeads] = useState<Lead[]>(buscaStore.leads);
  const [totalLeads, setTotalLeads] = useState(buscaStore.totalLeads);
  const [selectedLead, setSelectedLead] = useState<Lead | null>(null);
  const [checkedIds, setCheckedIds] = useState<Set<string>>(new Set());
  const [viewMode, setViewMode] = useState<"painel" | "mapa" | "kanban">("painel");

  // Filtros avançados
  const [filtroTexto, setFiltroTexto] = useState("");
  const [filtroStatus, setFiltroStatus] = useState("todos");
  const [filtroApenasTelefone, setFiltroApenasTelefone] = useState(false);
  const [filtroApenasWhatsapp, setFiltroApenasWhatsapp] = useState(false);
  const [filtroOcultarContatados, setFiltroOcultarContatados] = useState(false);
  const [filtroSite, setFiltroSite] = useState("todos");
  const [filtroNotaMin, setFiltroNotaMin] = useState(0);
  const [filtroScoreMin, setFiltroScoreMin] = useState(0);
  const [showFiltrosModal, setShowFiltrosModal] = useState(false);
  const [exportadoFeedback, setExportadoFeedback] = useState(false);

  const [showCnpjModal, setShowCnpjModal] = useState(false);
  const [showEnvioMassaModal, setShowEnvioMassaModal] = useState(false);

  const [status, setStatus] = useState<BuscaStatus | null>(buscaStore.status);
  const [erro, setErro] = useState<string | null>(null);
  const [localizacaoResolvida, setLocalizacaoResolvida] = useState("");

  // Estados para progresso simulado contínuo
  const [simulatedProgressGlobal, setSimulatedProgressGlobal] = useState(buscaStore.simulatedGlobal);
  const [simulatedProgressLocal, setSimulatedProgressLocal] = useState(buscaStore.simulatedLocal);
  const [buscaCompleta, setBuscaCompleta] = useState(buscaStore.buscaCompleta);
  const [centerLat, setCenterLat] = useState<number | undefined>(undefined);
  const [centerLng, setCenterLng] = useState<number | undefined>(undefined);

  const pollingRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const catInputRef = useRef<HTMLDivElement>(null);
  const buscaTimestampRef = useRef<string | null>(buscaStore.buscaTimestamp);

  useEffect(() => { buscaStore.categoria = categoria; }, [categoria]);
  useEffect(() => { buscaStore.localizacao = localizacao; }, [localizacao]);
  useEffect(() => { buscaStore.raio = raio; }, [raio]);
  useEffect(() => { buscaStore.buscaRapida = buscaRapida; }, [buscaRapida]);
  useEffect(() => { buscaStore.buscaSuperRapida = buscaSuperRapida; }, [buscaSuperRapida]);
  useEffect(() => { buscaStore.ignorarFixos = ignorarFixos; }, [ignorarFixos]);
  useEffect(() => { buscaStore.buscaCompleta = buscaCompleta; }, [buscaCompleta]);
  useEffect(() => { buscaStore.simulatedGlobal = simulatedProgressGlobal; }, [simulatedProgressGlobal]);
  useEffect(() => { buscaStore.simulatedLocal = simulatedProgressLocal; }, [simulatedProgressLocal]);

  const sugestoes = useMemo(() => {
    if (!categoria.trim()) return CATEGORIAS_SUGERIDAS;
    const q = categoria.toLowerCase();
    return CATEGORIAS_SUGERIDAS.filter((c) => c.toLowerCase().includes(q));
  }, [categoria]);

  // Fecha sugestoes ao clicar fora
  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (catInputRef.current && !catInputRef.current.contains(e.target as Node)) {
        setShowSugestoes(false);
      }
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  const carregarLeads = useCallback(async (desde?: string) => {
    try {
      const data = await buscarLeadsSalvos(desde);
      const lista = (data.leads ?? []).map(apiLeadToLead);
      setLeads(lista);
      setTotalLeads(data.total ?? lista.length);
      buscaStore.leads = lista;
      buscaStore.totalLeads = data.total ?? lista.length;
    } catch {
      // silencioso
    }
  }, []);

  const lastTotalRef = useRef(0);

  const iniciarPolling = useCallback(() => {
    if (pollingRef.current) clearInterval(pollingRef.current);
    lastTotalRef.current = 0;
    pollingRef.current = setInterval(async () => {
      try {
        const s = await obterStatusBusca();
        setStatus(s);
        buscaStore.status = s;

        if (s.rodando && s.total - lastTotalRef.current >= 50) {
          lastTotalRef.current = s.total;
          void carregarLeads(buscaTimestampRef.current ?? undefined);
        }

        if (!s.rodando) {
          clearInterval(pollingRef.current!);
          pollingRef.current = null;
          await carregarLeads(buscaTimestampRef.current ?? undefined);
          setSimulatedProgressGlobal(100);
          setSimulatedProgressLocal(100);
        }
      } catch {
        clearInterval(pollingRef.current!);
      }
    }, 1500);
  }, [carregarLeads]);

  useEffect(() => {
    const checarStatusInicial = async () => {
      try {
        const s = await obterStatusBusca();
        setStatus(s);
        buscaStore.status = s;

        if (s.rodando) {
          iniciarPolling();
          void carregarLeads(buscaTimestampRef.current ?? undefined);
        } else if (buscaTimestampRef.current) {
          void carregarLeads(buscaTimestampRef.current);
        }
      } catch {
        // backend ainda inicializando
      }
    };

    void checarStatusInicial();
    return () => {
      if (pollingRef.current) clearInterval(pollingRef.current);
    };
  }, [carregarLeads, iniciarPolling]);

  // Efeito para Progresso Simulado (Fake Progress)
  useEffect(() => {
    if (!status?.rodando) return;

    const realGlobal = status.progresso_global ?? 0;
    const realLocal = status.total > 0 ? (status.progresso / status.total) * 100 : 0;

    const interval = setInterval(() => {
      setSimulatedProgressGlobal((prev) => {
        const base = Math.max(prev, realGlobal);
        if (base < realGlobal) return Math.min(base + 2, realGlobal);
        const nextThreshold = Math.ceil((realGlobal + 1) / 10) * 10;
        const maxFake = Math.min(nextThreshold, 95);
        if (base < maxFake) return base + (maxFake - base) * 0.02;
        return base;
      });

      setSimulatedProgressLocal((prev) => {
        const base = Math.max(prev, realLocal);
        if (base < realLocal) return Math.min(base + 5, realLocal);
        if (base < 95) return base + (95 - base) * 0.05;
        return base;
      });
    }, 200);

    return () => clearInterval(interval);
  }, [status]);

  const handleBuscar = async () => {
    if (status?.rodando) {
      try {
        await pararBusca();
        setStatus((prev) => (prev ? { ...prev, mensagem: "Parando busca...", rodando: false } : null));
      } catch {
        // ignora
      }
      return;
    }

    if (!localizacao.trim()) {
      setErro("Digite uma localizacao ou CEP");
      return;
    }
    setErro(null);
    setLeads([]);
    setCheckedIds(new Set());
    setSelectedLead(null);
    buscaStore.leads = [];
    buscaStore.totalLeads = 0;

    const agora = new Date(Date.now() - 2000).toISOString().replace("T", " ").slice(0, 19);
    buscaTimestampRef.current = agora;
    buscaStore.buscaTimestamp = agora;
    setStatus({ rodando: true, progresso: 0, total: 0, mensagem: "Iniciando...", erro: null });
    setSimulatedProgressGlobal(0);
    setSimulatedProgressLocal(0);

    try {
      const geoUrl = `https://nominatim.openstreetmap.org/search?q=${encodeURIComponent(localizacao)}&format=json&limit=1&countrycodes=br`;
      const geoRes = await fetch(geoUrl, { headers: { "User-Agent": "OlympusPainel/1.0" } });
      const geoData = (await geoRes.json()) as Array<{ lat: string; lon: string }>;
      if (geoData.length > 0) {
        setCenterLat(parseFloat(geoData[0].lat));
        setCenterLng(parseFloat(geoData[0].lon));
      }
    } catch {
      /* ignora erro de geocodificação */
    }

    try {
      const data = await iniciarBusca({
        categoria,
        localizacao,
        raio_km: raio,
        busca_rapida: buscaRapida,
        busca_super_rapida: buscaSuperRapida,
        ignorar_fixos: ignorarFixos,
        busca_completa: buscaCompleta,
      });
      if (data.localizacao_resolvida) setLocalizacaoResolvida(data.localizacao_resolvida);
      iniciarPolling();
    } catch (err) {
      const msg =
        err instanceof Error
          ? err.message
          : "Nao foi possivel conectar ao servidor. Verifique se o backend esta rodando.";
      setErro(msg);
      setStatus(null);
    }
  };

  const handleCheck = (id: string) => {
    const n = new Set(checkedIds);
    if (n.has(id)) {
      n.delete(id);
    } else {
      n.add(id);
    }
    setCheckedIds(n);
  };

  // Atualização de lead em tempo real pelo detalhe
  const handleLeadUpdate = (updated: Lead) => {
    setSelectedLead(updated);
    setLeads(prev => prev.map(l => l.id === updated.id ? updated : l));
  };

  // Filtragem dos leads em tempo real
  const leadsFiltrados = useMemo(() => {
    return leads.filter(l => {
      if (filtroTexto.trim()) {
        const q = filtroTexto.toLowerCase();
        const match =
          l.empresa.toLowerCase().includes(q) ||
          l.categoria.toLowerCase().includes(q) ||
          l.telefone.includes(q) ||
          l.endereco.toLowerCase().includes(q) ||
          l.cidade.toLowerCase().includes(q);
        if (!match) return false;
      }
      if (filtroStatus !== "todos" && l.status?.toLowerCase() !== filtroStatus.toLowerCase()) {
        return false;
      }
      if (filtroApenasTelefone && (!l.telefone || l.telefone.trim() === "")) {
        return false;
      }
      if (filtroApenasWhatsapp && !l.temWhatsapp) {
        return false;
      }
      if (filtroSite === "sem_site" && l.site) {
        return false;
      }
      if (filtroSite === "com_site" && !l.site) {
        return false;
      }
      if (filtroNotaMin > 0 && l.avaliacao < filtroNotaMin) {
        return false;
      }
      if (filtroScoreMin > 0 && (l.score ?? 0) < filtroScoreMin) {
        return false;
      }
      if (filtroOcultarContatados && l.status && l.status !== "novo") {
        return false;
      }
      return true;
    });
  }, [leads, filtroTexto, filtroStatus, filtroApenasTelefone, filtroApenasWhatsapp, filtroOcultarContatados, filtroSite, filtroNotaMin, filtroScoreMin]);

  // Contagem de filtros ativos
  const totalFiltrosAtivos = useMemo(() => {
    return [
      filtroStatus !== "todos",
      filtroApenasTelefone,
      filtroApenasWhatsapp,
      filtroOcultarContatados,
      filtroSite !== "todos",
      filtroNotaMin > 0,
      filtroScoreMin > 0,
      filtroTexto.trim().length > 0,
    ].filter(Boolean).length;
  }, [filtroStatus, filtroApenasTelefone, filtroApenasWhatsapp, filtroOcultarContatados, filtroSite, filtroNotaMin, filtroScoreMin, filtroTexto]);

  const limparFiltros = () => {
    setFiltroTexto("");
    setFiltroStatus("todos");
    setFiltroApenasTelefone(false);
    setFiltroApenasWhatsapp(false);
    setFiltroOcultarContatados(false);
    setFiltroSite("todos");
    setFiltroNotaMin(0);
    setFiltroScoreMin(0);
  };

  // Selecionar todos os leads filtrados
  const todosSelecionados = leadsFiltrados.length > 0 && leadsFiltrados.every(l => checkedIds.has(l.id));
  const alternarSelecionarTodos = () => {
    if (todosSelecionados) {
      setCheckedIds(new Set());
    } else {
      setCheckedIds(new Set(leadsFiltrados.map(l => l.id)));
    }
  };

  // Exportar para CSV
  const handleExportar = () => {
    const alvos = checkedIds.size > 0
      ? leads.filter(l => checkedIds.has(l.id))
      : leadsFiltrados;

    if (alvos.length === 0) {
      alert("Nenhum lead disponível para exportar!");
      return;
    }

    const headers = [
      "Empresa", "Categoria", "Telefone", "Endereço", "Cidade",
      "Estado", "Avaliação", "Total Avaliações", "Score", "Status", "Site"
    ];

    const rows = alvos.map(l => [
      `"${(l.empresa || "").replace(/"/g, '""')}"`,
      `"${(l.categoria || "").replace(/"/g, '""')}"`,
      `"${(l.telefone || "").replace(/"/g, '""')}"`,
      `"${(l.endereco || "").replace(/"/g, '""')}"`,
      `"${(l.cidade || "").replace(/"/g, '""')}"`,
      `"${(l.estado || "").replace(/"/g, '""')}"`,
      l.avaliacao || 0,
      l.totalAvaliacoes || 0,
      l.score || 0,
      `"${l.status || "novo"}"`,
      `"${(l.site || "").replace(/"/g, '""')}"`
    ]);

    const csvContent = "\uFEFF" + [headers.join(","), ...rows.map(r => r.join(","))].join("\n");
    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    const dataStr = new Date().toISOString().split("T")[0];
    link.download = `leads_olympus_${checkedIds.size > 0 ? "selecionados_" : ""}${dataStr}.csv`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);

    setExportadoFeedback(true);
    setTimeout(() => setExportadoFeedback(false), 3000);
  };

  return (
    <div className="buscar-page">
      {/* FILTROS LATERAL */}
      <aside className="filters-panel">
        <div>
          <span style={{ fontSize: "0.72rem", color: "#fbbf24", fontWeight: 700, letterSpacing: "0.06em", textTransform: "uppercase" }}>
            Etapa 1: Tanque de Leads
          </span>
          <h2 className="filters-title" style={{ marginTop: 2 }}>Coleta Autônoma de Leads</h2>
        </div>

        {/* Banner de Acesso Rápido ao Caçador Web IA */}
        <a
          href="#/agente"
          style={{
            display: "flex",
            alignItems: "center",
            gap: 10,
            padding: "10px 12px",
            borderRadius: 8,
            background: "linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(79, 70, 229, 0.25))",
            border: "1px solid rgba(99, 102, 241, 0.35)",
            color: "#c7d2fe",
            textDecoration: "none",
            fontSize: "0.8rem",
            fontWeight: 600,
            marginTop: 4,
            marginBottom: 6,
            transition: "all 0.2s ease"
          }}
        >
          <div style={{ width: 28, height: 28, borderRadius: 6, background: "rgba(99, 102, 241, 0.3)", display: "flex", alignItems: "center", justifyContent: "center" }}>
            <Globe size={16} color="#818cf8" />
          </div>
          <div style={{ flex: 1 }}>
            <span style={{ color: "#ffffff", display: "block", fontSize: "0.82rem" }}>Caçador Web com IA</span>
            <span style={{ fontSize: "0.7rem", color: "#a5b4fc", fontWeight: 400 }}>A IA busca leads na internet para você</span>
          </div>
          <ArrowRight size={14} color="#818cf8" />
        </a>

        {/* Categoria com autocomplete */}
        <div className="filter-group" ref={catInputRef}>
          <label>Nicho Comercial / Segmento</label>
          <div style={{ position: "relative" }}>
            <div className="select-wrapper">
              <input
                type="text"
                placeholder="Ex: clinica medica, restaurante..."
                value={categoria}
                onChange={e => { setCategoria(e.target.value); setShowSugestoes(true); }}
                onFocus={() => setShowSugestoes(true)}
                autoComplete="off"
              />
              <Search size={14} className="select-icon" />
            </div>
            {showSugestoes && sugestoes.length > 0 && (
              <div className="autocomplete-dropdown" style={{ maxHeight: "240px", overflowY: "auto", zIndex: 100 }}>
                {sugestoes.map(s => (
                  <button
                    key={s}
                    type="button"
                    className="autocomplete-item"
                    style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "8px 12px", width: "100%", textAlign: "left" }}
                    onClick={() => {
                      setCategoria(s);
                      setShowSugestoes(false);
                    }}
                  >
                    <span>{s}</span>
                    {s === "Todos os Comércios (Geral)" && (
                      <span style={{ fontSize: "0.7rem", opacity: 0.8, background: "rgba(59,130,246,0.2)", color: "#60a5fa", padding: "2px 6px", borderRadius: "4px" }}>
                        Máximo
                      </span>
                    )}
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Localizacao */}
        <div className="filter-group">
          <label>Cidade Alvo (Varredura Multi-Polos)</label>
          <div className="select-wrapper">
            <input
              type="text"
              placeholder="Ex: Florianópolis, SC ou Campinas, SP"
              value={localizacao}
              onChange={e => setLocalizacao(e.target.value)}
            />
            <MapPin size={14} className="select-icon" />
          </div>
          {localizacaoResolvida && (
            <span className="loc-resolvida"><CheckCircle2 size={12} /> {localizacaoResolvida}</span>
          )}
        </div>

        {/* Raio */}
        <div className="filter-group">
          <label>Raio de Cobertura: <strong>{raio} km</strong> (Polos + Grade Radial)</label>
          <input
            type="range" min={1} max={100} value={raio}
            onChange={e => setRaio(Number(e.target.value))}
            className="range-slider"
          />
          <div className="range-labels"><span>1 km</span><span>100 km</span></div>
        </div>

        {/* Opções Avançadas de Busca */}
        <div style={{ display: "flex", flexDirection: "column", gap: "8px", marginBottom: "8px" }}>
          <div className="filter-toggle" style={{ padding: "4px 0" }}>
            <span style={{ fontSize: "0.82rem", fontWeight: 500 }}>⚡ Busca rápida (multi-abas)</span>
            <label className="toggle-switch">
              <input
                type="checkbox"
                checked={buscaRapida}
                onChange={e => setBuscaRapida(e.target.checked)}
              />
              <span className="toggle-thumb" />
            </label>
          </div>
          <div className="filter-toggle" style={{ padding: "4px 0" }}>
            <span style={{ fontSize: "0.82rem", fontWeight: 500 }}>🚀 Busca SUPER Rápida</span>
            <label className="toggle-switch">
              <input
                type="checkbox"
                checked={buscaSuperRapida}
                onChange={e => setBuscaSuperRapida(e.target.checked)}
              />
              <span className="toggle-thumb" />
            </label>
          </div>
          {buscaSuperRapida && (
            <div style={{ fontSize: "0.75rem", color: "var(--accent-red)", padding: "0 4px", marginTop: "-4px", marginBottom: "4px" }}>
              Aviso: isso pode lagar um pouco o seu computador.
            </div>
          )}
          <div className="filter-toggle" style={{ padding: "4px 0" }}>
            <span style={{ fontSize: "0.82rem", fontWeight: 600, color: "var(--accent-green, #10b981)" }}>🔥 Apenas WhatsApp (ignorar fixos)</span>
            <label className="toggle-switch">
              <input
                type="checkbox"
                checked={ignorarFixos}
                onChange={e => setIgnorarFixos(e.target.checked)}
              />
              <span className="toggle-thumb" />
            </label>
          </div>
          <div className="filter-toggle" style={{ padding: "4px 0", marginTop: "4px", borderTop: "1px solid var(--border-color)" }}>
            <span style={{ fontSize: "0.82rem", fontWeight: 500, color: "var(--accent-blue)" }}>⏳ Busca Completa (sem tempo lim.)</span>
            <label className="toggle-switch">
              <input
                type="checkbox"
                checked={buscaCompleta}
                onChange={e => setBuscaCompleta(e.target.checked)}
              />
              <span className="toggle-thumb" />
            </label>
          </div>
        </div>

        {/* Botoes de Busca e Parar */}
        <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
          {status?.rodando ? (
            <button
              className="btn-search"
              onClick={handleBuscar}
              style={{ flex: 1, backgroundColor: "var(--accent-red)", borderColor: "var(--accent-red)" }}
            >
              <Loader2 size={14} className="spin" /> Parar Busca (mostrar resultados)
            </button>
          ) : (
            <button
              className="btn-search"
              onClick={handleBuscar}
              style={{ flex: 1 }}
            >
              <Search size={14} /> Buscar leads
            </button>
          )}

          <button
            type="button"
            className="btn-secondary"
            onClick={() => setShowCnpjModal(true)}
            style={{
              width: "100%",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              gap: "8px",
              padding: "10px 16px",
              borderRadius: "8px",
              border: "1px solid var(--border-color)",
              background: "rgba(59, 130, 246, 0.1)",
              color: "#60a5fa",
              cursor: "pointer",
              fontWeight: 600,
              fontSize: "0.88rem",
              transition: "all 0.2s ease"
            }}
          >
            <Building2 size={15} /> Buscar via CNPJ (Esqueleto)
          </button>
        </div>

        {/* Erro */}
        {erro && (
          <div className="erro-box"><AlertCircle size={14} /> {erro}</div>
        )}

        {/* Progresso */}
        {status?.rodando && (
          <BuscaProgressBanner
            status={status}
            simulatedProgressGlobal={simulatedProgressGlobal}
            simulatedProgressLocal={simulatedProgressLocal}
          />
        )}

        {/* Concluido */}
        {status && !status.rodando && !status.erro && status.mensagem && (
          <div className="sucesso-box"><CheckCircle2 size={14} /> {status.mensagem}</div>
        )}

        {/* Erro da busca */}
        {status?.erro && (
          <div className="erro-box"><AlertCircle size={14} /> {status.erro}</div>
        )}

        {/* Tabs de visualizacao */}
        <div className="view-tabs">
          <button 
            className={`view-tab ${viewMode === "mapa" ? "view-tab-active" : ""}`}
            onClick={() => setViewMode("mapa")}
          >
            <MapIcon size={14} /><span>Mapa</span>
          </button>
          <button 
            className={`view-tab ${viewMode === "kanban" ? "view-tab-active" : ""}`}
            onClick={() => setViewMode("kanban")}
          >
            <Grid size={14} /><span>Kanban</span>
          </button>
          <button 
            className={`view-tab ${viewMode === "painel" ? "view-tab-active" : ""}`}
            onClick={() => setViewMode("painel")}
          >
            <SlidersHorizontal size={14} /><span>Painel</span>
          </button>
        </div>

        {/* Filtros rapidos no sidebar */}
        <div className="advanced-filters">
          <div className="filter-group">
            <label>Avaliacao minima</label>
            <div className="select-wrapper">
              <select value={filtroNotaMin} onChange={e => setFiltroNotaMin(Number(e.target.value))}>
                <option value={0}>Qualquer</option>
                <option value={3}>3.0+</option>
                <option value={4}>4.0+</option>
                <option value={4.5}>4.5+</option>
              </select>
              <ChevronDown size={14} className="select-icon" />
            </div>
          </div>
          <div className="filter-toggle">
            <span>Apenas com telefone</span>
            <label className="toggle-switch">
              <input
                type="checkbox"
                checked={filtroApenasTelefone}
                onChange={e => setFiltroApenasTelefone(e.target.checked)}
              />
              <span className="toggle-thumb" />
            </label>
          </div>
          <div className="filter-toggle">
            <span>Apenas com WhatsApp</span>
            <label className="toggle-switch">
              <input
                type="checkbox"
                checked={filtroApenasWhatsapp}
                onChange={e => setFiltroApenasWhatsapp(e.target.checked)}
              />
              <span className="toggle-thumb" />
            </label>
          </div>
          <div className="filter-toggle">
            <span>Apenas sem site</span>
            <label className="toggle-switch">
              <input
                type="checkbox"
                checked={filtroSite === "sem_site"}
                onChange={e => setFiltroSite(e.target.checked ? "sem_site" : "todos")}
              />
              <span className="toggle-thumb" />
            </label>
          </div>
          <div className="filter-toggle">
            <span>Ocultar já contatados</span>
            <label className="toggle-switch">
              <input
                type="checkbox"
                checked={filtroOcultarContatados}
                onChange={e => setFiltroOcultarContatados(e.target.checked)}
              />
              <span className="toggle-thumb" />
            </label>
          </div>
        </div>
      </aside>

      {/* RESULTADOS */}
      <section className="results-panel">
        <header className="results-header">
          <h3>
            <strong>{leadsFiltrados.length}</strong> de <strong>{totalLeads}</strong> leads encontrados{" "}
            {checkedIds.size > 0 && (
              <span style={{ color: "var(--accent-blue)", fontWeight: 600 }}>
                ({checkedIds.size} selecionado{checkedIds.size > 1 ? "s" : ""})
              </span>
            )}
            {totalFiltrosAtivos > 0 && (
              <span className="text-muted" style={{ marginLeft: 8, fontSize: 13 }}>
                • {totalFiltrosAtivos} filtro(s) ativo(s)
              </span>
            )}
          </h3>

          <div className="results-actions">
            {/* BOTÃO ENVIO EM MASSA */}
            {checkedIds.size > 0 && (
              <button
                className="btn-primary"
                onClick={() => setShowEnvioMassaModal(true)}
                title={`Enviar mensagem para ${checkedIds.size} leads`}
                style={{ display: "flex", alignItems: "center", gap: 6, padding: "8px 16px" }}
              >
                <Send size={14} /> Envio Automático ({checkedIds.size})
              </button>
            )}

            {/* BOTÃO EXPORTAR */}
            <button
              className={`btn-outline ${exportadoFeedback ? "active" : ""}`}
              onClick={handleExportar}
              title={checkedIds.size > 0 ? `Exportar ${checkedIds.size} leads selecionados` : "Exportar leads para CSV"}
            >
              {exportadoFeedback ? (
                <><Check size={14} color="var(--accent-green)" /> Exportado!</>
              ) : (
                <><Download size={14} /> Exportar {checkedIds.size > 0 ? `(${checkedIds.size})` : ""}</>
              )}
            </button>

            {/* BOTÃO FILTROS */}
            <button
              className={`btn-outline ${totalFiltrosAtivos > 0 || showFiltrosModal ? "active" : ""}`}
              onClick={() => setShowFiltrosModal(!showFiltrosModal)}
            >
              <SlidersHorizontal size={14} />
              Filtros
              {totalFiltrosAtivos > 0 && (
                <span className="badge-count">{totalFiltrosAtivos}</span>
              )}
            </button>
          </div>
        </header>

        {/* FEEDBACK EXPORTAÇÃO */}
        {exportadoFeedback && (
          <div className="export-toast">
            <CheckCircle2 size={18} />
            Arquivo CSV baixado com sucesso!
          </div>
        )}

        {/* MODAL / DROPDOWN DE FILTROS */}
        {showFiltrosModal && (
          <div className="filtros-modal-overlay" onClick={() => setShowFiltrosModal(false)}>
            <div className="filtros-modal" onClick={e => e.stopPropagation()}>
              <div className="filtros-modal-header">
                <h4><Filter size={16} /> Filtros de Leads</h4>
                <button className="detail-close" onClick={() => setShowFiltrosModal(false)}>
                  <X size={16} />
                </button>
              </div>

              <div className="filtros-modal-body">
                {/* Busca rápida */}
                <div className="filter-group filtros-input-full">
                  <label>Buscar por texto (Nome, Categoria, Cidade, Telefone)</label>
                  <div className="select-wrapper">
                    <input
                      type="text"
                      placeholder="Filtrar por qualquer palavra..."
                      value={filtroTexto}
                      onChange={e => setFiltroTexto(e.target.value)}
                    />
                    {filtroTexto && (
                      <X
                        size={14}
                        style={{ position: "absolute", right: 12, cursor: "pointer" }}
                        onClick={() => setFiltroTexto("")}
                      />
                    )}
                  </div>
                </div>

                {/* Status / Temperatura */}
                <div className="filter-group filtros-input-full">
                  <label>Status do Lead</label>
                  <div className="filter-chip-group">
                    {["todos", "novo", "quente", "morno", "frio", "contatado", "qualificado", "fechado"].map(st => (
                      <button
                        key={st}
                        className={`filter-chip ${filtroStatus === st ? "active" : ""}`}
                        onClick={() => setFiltroStatus(st)}
                      >
                        {st.charAt(0).toUpperCase() + st.slice(1)}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Presença de Site */}
                <div className="filter-group">
                  <label>Website</label>
                  <div className="select-wrapper">
                    <select value={filtroSite} onChange={e => setFiltroSite(e.target.value)}>
                      <option value="todos">Todos os leads</option>
                      <option value="sem_site">Apenas SEM site</option>
                      <option value="com_site">Apenas COM site</option>
                    </select>
                    <ChevronDown size={14} className="select-icon" />
                  </div>
                </div>

                {/* Avaliação mínima */}
                <div className="filter-group">
                  <label>Avaliação Mínima (Estrelas)</label>
                  <div className="select-wrapper">
                    <select value={filtroNotaMin} onChange={e => setFiltroNotaMin(Number(e.target.value))}>
                      <option value={0}>Qualquer avaliação</option>
                      <option value={3}>⭐ 3.0+</option>
                      <option value={4}>⭐ 4.0+</option>
                      <option value={4.5}>⭐ 4.5+</option>
                    </select>
                    <ChevronDown size={14} className="select-icon" />
                  </div>
                </div>

                {/* Score mínimo */}
                <div className="filter-group">
                  <label>Score Mínimo</label>
                  <div className="select-wrapper">
                    <select value={filtroScoreMin} onChange={e => setFiltroScoreMin(Number(e.target.value))}>
                      <option value={0}>Qualquer score</option>
                      <option value={30}>30+ pontos</option>
                      <option value={50}>50+ pontos</option>
                      <option value={70}>70+ pontos</option>
                    </select>
                    <ChevronDown size={14} className="select-icon" />
                  </div>
                </div>

                {/* Apenas com telefone */}
                <div className="filter-group" style={{ justifyContent: "center" }}>
                  <label>Telefone</label>
                  <div className="filter-toggle" style={{ marginTop: 4 }}>
                    <span>Apenas com número</span>
                    <label className="toggle-switch">
                      <input
                        type="checkbox"
                        checked={filtroApenasTelefone}
                        onChange={e => setFiltroApenasTelefone(e.target.checked)}
                      />
                      <span className="toggle-thumb" />
                    </label>
                  </div>
                </div>

                {/* Apenas com WhatsApp */}
                <div className="filter-group" style={{ justifyContent: "center" }}>
                  <label>WhatsApp</label>
                  <div className="filter-toggle" style={{ marginTop: 4 }}>
                    <span>Apenas com WhatsApp</span>
                    <label className="toggle-switch">
                      <input
                        type="checkbox"
                        checked={filtroApenasWhatsapp}
                        onChange={e => setFiltroApenasWhatsapp(e.target.checked)}
                      />
                      <span className="toggle-thumb" />
                    </label>
                  </div>
                </div>
              </div>

              <div className="filtros-modal-footer">
                <button className="btn-limpar" onClick={limparFiltros}>
                  Limpar todos os filtros
                </button>
                <button className="btn-search" style={{ padding: "8px 16px" }} onClick={() => setShowFiltrosModal(false)}>
                  Ver {leadsFiltrados.length} leads
                </button>
              </div>
            </div>
          </div>
        )}

        {/* ESTADO VAZIO */}
        {leadsFiltrados.length === 0 && !status?.rodando && (
          <div className="empty-state">
            <Search size={48} opacity={0.2} />
            <p>{leads.length === 0 ? "Nenhum lead encontrado ainda." : "Nenhum lead corresponde aos filtros ativos."}</p>
            {leads.length > 0 ? (
              <button className="btn-outline" onClick={limparFiltros} style={{ marginTop: 8 }}>
                Limpar filtros
              </button>
            ) : (
              <p className="text-muted">Preencha a categoria e localizacao e clique em Buscar leads.</p>
            )}
          </div>
        )}

        {/* ANIMAÇÃO DE CARREGAMENTO */}
        {status?.rodando && leadsFiltrados.length === 0 && (
          <div className="loading-radar-container">
             <div className="radar-wrapper">
               <MapIcon size={64} className="radar-map-icon" />
               <div className="radar-scanner"></div>
             </div>
             <p className="radar-text">Mapeando região e encontrando leads...</p>
             <p className="radar-subtext">{status.mensagem}</p>
          </div>
        )}

        {/* LISTA DE LEADS OU MAPA */}
        {leadsFiltrados.length > 0 && viewMode === "mapa" && (
          <div style={{ flex: 1, minHeight: "500px", display: "flex", flexDirection: "column" }}>
            <LeadMap 
              leads={leadsFiltrados} 
              radiusKm={raio}
              centerLat={centerLat}
              centerLng={centerLng}
              onLeadClick={(lead) => setSelectedLead(lead)} 
            />
          </div>
        )}

        {leadsFiltrados.length > 0 && viewMode === "kanban" && (
          <div style={{ flex: 1, padding: "0 20px" }}>
            <KanbanBoard 
              leads={leadsFiltrados}
              onLeadClick={(lead) => setSelectedLead(lead)}
              onLeadUpdate={(leadAtualizado) => {
                setLeads(prev => prev.map(l => l.id === leadAtualizado.id ? leadAtualizado : l));
              }}
            />
          </div>
        )}

        {leadsFiltrados.length > 0 && viewMode === "painel" && (
          <div className="table-container">
            <table className="leads-table">
              <thead>
                <tr>
                  <th style={{ width: 40 }}>
                    <input
                      type="checkbox"
                      checked={todosSelecionados}
                      onChange={alternarSelecionarTodos}
                      title={todosSelecionados ? "Desmarcar todos" : "Selecionar todos"}
                    />
                  </th>
                  <th>Empresa</th>
                  <th>Categoria</th>
                  <th>Avaliacao</th>
                  <th>Telefone</th>
                  <th>Score</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {leadsFiltrados.map(lead => (
                  <LeadRow
                    key={lead.id}
                    lead={lead}
                    selected={selectedLead?.id === lead.id}
                    checked={checkedIds.has(lead.id)}
                    onCheck={handleCheck}
                    onClick={setSelectedLead}
                  />
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* DETALHE */}
      <LeadDetailPanel
        lead={selectedLead}
        onClose={() => setSelectedLead(null)}
        onLeadUpdate={handleLeadUpdate}
      />

      {/* Modal / Esqueleto de Busca por CNPJ */}
      {showCnpjModal && <BuscaCnpjModal onClose={() => setShowCnpjModal(false)} />}

      {/* Modal de Disparo em Massa Inteligente (Anti-Ban) */}
      <ModalEnvioMassa
        isOpen={showEnvioMassaModal}
        leadsSelecionados={leads.filter(l => checkedIds.has(l.id))}
        onClose={() => setShowEnvioMassaModal(false)}
        onSuccess={() => {
          setCheckedIds(new Set());
          carregarLeads();
        }}
      />
    </div>
  );
}
